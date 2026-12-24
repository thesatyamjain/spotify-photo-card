from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse
import json
import re
import sys
import urllib.request

HOST = "127.0.0.1"
PORT = 3000
PUBLIC_DIR = Path(__file__).parent / "public"
ALLOWED_TYPES = {"track", "album", "playlist", "episode", "show", "artist"}
SHORT_HOSTS = {"spotify.link", "spotify.app.link"}
SPOTIFY_ID_RE = re.compile(r"^[A-Za-z0-9]{22}$")
EMBEDDED_LINK_RE = re.compile(r"(https?://(?:open\.spotify\.com|spotify\.link|spotify\.app\.link)/[^\s]+|spotify:[a-z]+:[A-Za-z0-9]{22})")


def extract_candidate(raw: str) -> str:
    if not isinstance(raw, str):
        return ""
    text = raw.strip()
    m = EMBEDDED_LINK_RE.search(text)
    return m.group(1) if m else text


def resolve_short_link(url: str) -> str:
    """Resolve an allowlisted Spotify short link (spotify.link) to its target URL."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        return resp.geturl()


def parse_spotify_url(raw: str):
    """Strictly parse a Spotify web URL or URI into {type, id, uri, webUrl}, or None."""
    text = extract_candidate(raw)
    if not text or len(text) > 512:
        return None

    if text.startswith("spotify:"):
        parts = text.split(":")
        if len(parts) != 3:
            return None
        _, kind, item_id = parts
        if kind not in ALLOWED_TYPES or not SPOTIFY_ID_RE.match(item_id):
            return None
        return {
            "type": kind,
            "id": item_id,
            "uri": f"spotify:{kind}:{item_id}",
            "webUrl": f"https://open.spotify.com/{kind}/{item_id}",
        }

    try:
        parsed = urlparse(text)
    except ValueError:
        return None
    if parsed.scheme not in {"https", "http"} or parsed.hostname != "open.spotify.com":
        return None

    segments = [s for s in parsed.path.split("/") if s]
    if segments and segments[0].startswith("intl-"):
        segments.pop(0)
    if segments and segments[0] == "embed":
        segments.pop(0)
    if len(segments) < 2:
        return None

    kind, item_id = segments[0], segments[1]
    if kind not in ALLOWED_TYPES or not SPOTIFY_ID_RE.match(item_id):
        return None

    return {
        "type": kind,
        "id": item_id,
        "uri": f"spotify:{kind}:{item_id}",
        "webUrl": f"https://open.spotify.com/{kind}/{item_id}",
    }


def fetch_text(url: str, max_bytes: int = 1024 * 1024) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        if resp.status < 200 or resp.status >= 300:
            raise RuntimeError(f"Upstream {resp.status}")
        data = resp.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise RuntimeError("Upstream response too large")
        return data.decode("utf-8", errors="replace")


def fetch_spotify_details(parsed: dict, bg: str = "121212", fg: str = "white") -> dict:
    scannable_url = f"https://scannables.scdn.co/uri/plain/svg/{bg}/{fg}/640/{parsed['uri']}"
    embed_url = f"https://open.spotify.com/embed/{parsed['type']}/{parsed['id']}"
    oembed_url = f"https://open.spotify.com/oembed?url={quote(parsed['webUrl'], safe='')}"

    scannable_svg = fetch_text(scannable_url, 256 * 1024)
    try:
        embed_html = fetch_text(embed_url, 1024 * 1024)
    except Exception:
        embed_html = ""

    title = ""
    artist = ""
    duration_ms = 0
    cover_url = ""

    match = re.search(r'id="__NEXT_DATA__"[^>]*>([\s\S]*?)</script>', embed_html)
    if match:
        try:
            data = json.loads(match.group(1))
            entity = data.get("props", {}).get("pageProps", {}).get("state", {}).get("data", {}).get("entity", {})
            if isinstance(entity, dict):
                title = entity.get("name") or entity.get("title") or ""
                artists = entity.get("artists")
                if isinstance(artists, list) and artists:
                    artist = ", ".join(a.get("name", "") for a in artists if a.get("name"))
                elif entity.get("subtitle"):
                    artist = str(entity["subtitle"])
                duration_ms = int(entity.get("duration") or 0)
                imgs = entity.get("coverArt", {}).get("sources") or entity.get("visualIdentity", {}).get("image")
                if isinstance(imgs, list) and imgs and imgs[0].get("url"):
                    cover_url = imgs[0]["url"]
        except Exception:
            pass

    if not title:
        oembed = json.loads(fetch_text(oembed_url, 64 * 1024))
        title = oembed.get("title") or "Untitled"
        cover_url = cover_url or oembed.get("thumbnail_url") or ""

    return {
        "uri": parsed["uri"],
        "type": parsed["type"],
        "id": parsed["id"],
        "webUrl": parsed["webUrl"],
        "title": title or "Untitled",
        "artist": artist or "Spotify",
        "durationMs": duration_ms,
        "scannableSvg": scannable_svg,
        "coverUrl": cover_url,
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def send_json(self, status: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        req = urlparse(self.path)
        if req.path == "/api/spotify":
            qs = parse_qs(req.query)
            raw_url = extract_candidate(qs.get("url", [""])[0])
            raw_bg = qs.get("bg", ["121212"])[0].lstrip("#")
            raw_fg = qs.get("fg", ["white"])[0]
            bg = raw_bg if re.fullmatch(r"[0-9a-fA-F]{6}", raw_bg) else "121212"
            fg = raw_fg if raw_fg in {"white", "black"} else "white"
            try:
                candidate = urlparse(raw_url)
                if candidate.scheme in {"https", "http"} and candidate.hostname in SHORT_HOSTS:
                    raw_url = resolve_short_link(raw_url)
            except Exception:
                pass
            parsed = parse_spotify_url(raw_url)
            if not parsed:
                return self.send_json(400, {"error": "Enter a valid Spotify track, album, playlist, or episode link."})
            try:
                return self.send_json(200, fetch_spotify_details(parsed, bg=bg, fg=fg))
            except Exception as exc:
                return self.send_json(502, {"error": f"Could not fetch Spotify details: {exc}"})

        if req.path in {"/", "/index.html"}:
            html = (PUBLIC_DIR / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"Not found")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    server = ThreadingHTTPServer((HOST, port), Handler)
    print(f"Spotify Photo Card running at http://{HOST}:{port}", flush=True)
    server.serve_forever()
