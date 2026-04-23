# TinyLink

A minimal URL redirector. Point it at any URL, visitors get redirected there.

![Status](https://img.shields.io/badge/status-untested-lightgrey)
![Platform](https://img.shields.io/badge/platform-Node.js-green)
![License](https://img.shields.io/badge/license-MIT-green)

## What It Does

- `GET /` - Redirects to configured target URL
- `GET /admin` - Web form to update the target
- `POST /api/url` - API endpoint to update target programmatically

Basically a programmable redirect. Useful for:
- Short links you control
- Dynamic redirects (point your ngrok tunnel here)
- Vercel-deployable personal link shortener

## Installation

```bash
npm install
node index.js
```

Visit `http://localhost:3000/admin` to set a target URL.

## Deploy to Vercel

```bash
vercel
```

Set `ADMIN_PASSWORD` in Vercel environment variables.

**Note:** Vercel is serverless, so in-memory URL storage resets on cold starts. For persistence, set `TARGET_URL` as an env var, or use Vercel KV/Upstash.

## ngrok Auto-Sync

Automatically update TinyLink to point at your ngrok tunnel:

```bash
# Start ngrok
ngrok http 8080

# One-shot sync
python ngrok_sync.py

# Or watch continuously
python ngrok_sync.py --watch
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ADMIN_PASSWORD` | `changeme` | Password for admin access |
| `TARGET_URL` | (none) | Initial redirect target |
| `PORT` | `3000` | Local server port |

## API Examples

```bash
# Get current target
curl http://localhost:3000/api/url

# Set target via API
curl -X POST http://localhost:3000/api/url \
  -H "Content-Type: application/json" \
  -H "X-Admin-Password: changeme" \
  -d '{"url": "https://example.com"}'
```

## Status

**Untested** - Built it, never used it. Might work, might not.

## License

MIT
