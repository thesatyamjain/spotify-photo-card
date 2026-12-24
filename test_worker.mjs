import assert from 'node:assert/strict';
import worker, { parseSpotifyUrl } from './src/worker.js';

assert.deepEqual(
  parseSpotifyUrl('https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT?si=abc123'),
  {
    type: 'track',
    id: '4cOdK2wGLETKBW3PvgPWqT',
    uri: 'spotify:track:4cOdK2wGLETKBW3PvgPWqT',
    webUrl: 'https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT'
  }
);

assert.equal(parseSpotifyUrl('https://evil.com/track/4cOdK2wGLETKBW3PvgPWqT'), null);
assert.equal(parseSpotifyUrl('http://169.254.169.254/latest/meta-data/'), null);

const badRes = await worker.fetch(new Request('https://example.com/api/spotify?url=https://evil.com/track/4cOdK2wGLETKBW3PvgPWqT'));
assert.equal(badRes.status, 400);

console.log('All worker checks passed.');
