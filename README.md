# Spotify Photo Card

Create a printable, frame-ready Spotify-style photo card from any photo and Spotify link.

## Run Locally

```bash
python server.py
```

Open `http://127.0.0.1:3000`, upload a photo, paste a Spotify link, and print or download the PNG.

## Deploy (GitHub to Cloudflare Workers)

1. Push this directory to a GitHub repository.
2. In the Cloudflare Dashboard, go to **Workers & Pages -> Create -> Import a repository** and select your GitHub repo.
3. Keep the default build/deploy settings (`wrangler.jsonc` configures `src/worker.js` and `./public` static assets).
   - Or deploy directly from CLI: `npx wrangler deploy`

## Test

```bash
python test.py
node test_worker.mjs
```
