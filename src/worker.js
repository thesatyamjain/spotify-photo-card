const ALLOWED_TYPES = new Set(['track', 'album', 'playlist', 'episode', 'show', 'artist']);
const SHORT_HOSTS = new Set(['spotify.link', 'spotify.app.link']);
const SPOTIFY_ID_RE = /^[A-Za-z0-9]{22}$/;
const EMBEDDED_LINK_RE = /(https?:\/\/(?:open\.spotify\.com|spotify\.link|spotify\.app\.link)\/[^\s]+|spotify:[a-z]+:[A-Za-z0-9]{22})/;

export function extractCandidate(raw) {
  if (typeof raw !== 'string') return '';
  const text = raw.trim();
  const match = text.match(EMBEDDED_LINK_RE);
  return match ? match[1] : text;
}

export function parseSpotifyUrl(raw) {
  const text = extractCandidate(raw);
  if (!text || text.length > 512) return null;

  if (text.startsWith('spotify:')) {
    const parts = text.split(':');
    if (parts.length !== 3) return null;
    const [, type, id] = parts;
    if (!ALLOWED_TYPES.has(type) || !SPOTIFY_ID_RE.test(id)) return null;
    return {
      type,
      id,
      uri: `spotify:${type}:${id}`,
      webUrl: `https://open.spotify.com/${type}/${id}`
    };
  }

  let parsed;
  try {
    parsed = new URL(text);
  } catch {
    return null;
  }
  if (parsed.protocol !== 'https:' && parsed.protocol !== 'http:') return null;
  if (parsed.hostname !== 'open.spotify.com') return null;

  const segments = parsed.pathname.split('/').filter(Boolean);
  if (segments[0]?.startsWith('intl-')) segments.shift();
  if (segments[0] === 'embed') segments.shift();
  if (segments.length < 2) return null;

  const [type, id] = segments;
  if (!ALLOWED_TYPES.has(type) || !SPOTIFY_ID_RE.test(id)) return null;

  return {
    type,
    id,
    uri: `spotify:${type}:${id}`,
    webUrl: `https://open.spotify.com/${type}/${id}`
  };
}

async function fetchText(url, maxBytes = 1024 * 1024) {
  const res = await fetch(url, {
    headers: { 'User-Agent': 'Mozilla/5.0' },
    signal: AbortSignal.timeout(8000)
  });
  if (!res.ok) throw new Error(`Upstream ${res.status}`);
  const text = await res.text();
  if (text.length > maxBytes) throw new Error('Upstream response too large');
  return text;
}

async function fetchSpotifyDetails(parsed, bg, fg) {
  const scannableUrl = `https://scannables.scdn.co/uri/plain/svg/${bg}/${fg}/640/${parsed.uri}`;
  const embedUrl = `https://open.spotify.com/embed/${parsed.type}/${parsed.id}`;
  const oembedUrl = `https://open.spotify.com/oembed?url=${encodeURIComponent(parsed.webUrl)}`;

  const [scannableSvg, embedHtml] = await Promise.all([
    fetchText(scannableUrl, 256 * 1024),
    fetchText(embedUrl, 1024 * 1024).catch(() => '')
  ]);

  let title = '';
  let artist = '';
  let durationMs = 0;
  let coverUrl = '';

  const match = embedHtml.match(/id="__NEXT_DATA__"[^>]*>([\s\S]*?)<\/script>/);
  if (match) {
    try {
      const data = JSON.parse(match[1]);
      const entity = data?.props?.pageProps?.state?.data?.entity;
      if (entity && typeof entity === 'object') {
        title = entity.name || entity.title || '';
        if (Array.isArray(entity.artists) && entity.artists.length > 0) {
          artist = entity.artists.map((a) => a.name).filter(Boolean).join(', ');
        } else if (entity.subtitle) {
          artist = String(entity.subtitle);
        }
        durationMs = Number(entity.duration) || 0;
        const imgs = entity.coverArt?.sources || entity.visualIdentity?.image;
        if (Array.isArray(imgs) && imgs[0]?.url) coverUrl = imgs[0].url;
      }
    } catch {
      // Fall through to oEmbed if embed JSON shape changes.
    }
  }

  if (!title) {
    const oembed = JSON.parse(await fetchText(oembedUrl, 64 * 1024));
    title = oembed.title || 'Untitled';
    coverUrl = coverUrl || oembed.thumbnail_url || '';
  }

  return {
    uri: parsed.uri,
    type: parsed.type,
    id: parsed.id,
    webUrl: parsed.webUrl,
    title: title || 'Untitled',
    artist: artist || 'Spotify',
    durationMs,
    scannableSvg,
    coverUrl
  };
}

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'X-Content-Type-Options': 'nosniff'
    }
  });
}

export default {
  async fetch(request, env) {
    const reqUrl = new URL(request.url);

    if (request.method === 'GET' && reqUrl.pathname === '/api/spotify') {
      let rawUrl = extractCandidate(reqUrl.searchParams.get('url') || '');
      const rawBg = (reqUrl.searchParams.get('bg') || '121212').replace(/^#/, '');
      const rawFg = reqUrl.searchParams.get('fg') || 'white';
      const bg = /^[0-9a-fA-F]{6}$/.test(rawBg) ? rawBg : '121212';
      const fg = rawFg === 'black' || rawFg === 'white' ? rawFg : 'white';

      try {
        const candidate = new URL(rawUrl);
        if ((candidate.protocol === 'https:' || candidate.protocol === 'http:') && SHORT_HOSTS.has(candidate.hostname)) {
          const redirected = await fetch(rawUrl, {
            method: 'GET',
            redirect: 'follow',
            headers: { 'User-Agent': 'Mozilla/5.0' },
            signal: AbortSignal.timeout(8000)
          });
          rawUrl = redirected.url;
        }
      } catch {
        // Ignore invalid URL; parseSpotifyUrl will reject below.
      }

      const parsed = parseSpotifyUrl(rawUrl);
      if (!parsed) {
        return jsonResponse({ error: 'Enter a valid Spotify track, album, playlist, or episode link.' }, 400);
      }

      try {
        const details = await fetchSpotifyDetails(parsed, bg, fg);
        console.log(JSON.stringify({ event: 'spotify_fetch', type: parsed.type, id: parsed.id }));
        return jsonResponse(details, 200);
      } catch (err) {
        console.error(JSON.stringify({ event: 'spotify_fetch_error', error: err.message }));
        return jsonResponse({ error: `Could not fetch Spotify details: ${err.message}` }, 502);
      }
    }

    if (env?.ASSETS) {
      return env.ASSETS.fetch(request);
    }
    return new Response('Not found', { status: 404 });
  }
};
