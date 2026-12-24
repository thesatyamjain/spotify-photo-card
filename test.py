from server import parse_spotify_url

assert parse_spotify_url("https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT?si=abc123") == {
    "type": "track",
    "id": "4cOdK2wGLETKBW3PvgPWqT",
    "uri": "spotify:track:4cOdK2wGLETKBW3PvgPWqT",
    "webUrl": "https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT",
}

assert parse_spotify_url("https://open.spotify.com/intl-en/album/1ATL5GLyefJaxhQzSPVrLX")["uri"] == "spotify:album:1ATL5GLyefJaxhQzSPVrLX"
assert parse_spotify_url("spotify:playlist:37i9dQZF1DXcBWIGoYBM5M")["webUrl"] == "https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M"
assert parse_spotify_url("Listen to this https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT")["id"] == "4cOdK2wGLETKBW3PvgPWqT"

assert parse_spotify_url("https://evil.com/track/4cOdK2wGLETKBW3PvgPWqT") is None
assert parse_spotify_url("http://169.254.169.254/latest/meta-data/") is None
assert parse_spotify_url("https://open.spotify.com/track/too-short") is None
assert parse_spotify_url("") is None

print("All parse_spotify_url checks passed.")
