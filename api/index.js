/**
 * Vercel serverless function wrapper
 * Uses in-memory storage per instance (stateless between cold starts)
 */

const url = require('url');

// Storage - In Vercel, this persists only within a single instance
// For true persistence, use Vercel KV, Upstash, or similar
let targetUrl = process.env.TARGET_URL || null;

const ADMIN_PASSWORD = process.env.ADMIN_PASSWORD || 'changeme';

// HTML templates
const adminPage = (currentUrl, message = '') => `
<!DOCTYPE html>
<html>
<head>
  <title>TinyLink Admin</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body { font-family: system-ui, sans-serif; max-width: 500px; margin: 50px auto; padding: 20px; }
    input, button { padding: 10px; margin: 5px 0; width: 100%; box-sizing: border-box; }
    .msg { padding: 10px; background: #e8f5e9; border-radius: 4px; margin-bottom: 15px; }
    .current { color: #666; font-size: 14px; word-break: break-all; }
  </style>
</head>
<body>
  <h1>TinyLink Admin</h1>
  ${message ? `<div class="msg">${message}</div>` : ''}
  <p class="current">Current target: ${currentUrl || '(none set)'}</p>
  <form method="POST">
    <input type="password" name="password" placeholder="Admin password" required>
    <input type="url" name="url" placeholder="https://example.com" required>
    <button type="submit">Update Target URL</button>
  </form>
</body>
</html>
`;

const setupPage = `
<!DOCTYPE html>
<html>
<head>
  <title>TinyLink</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 500px; margin: 100px auto; text-align: center; }
    a { color: #0066cc; }
  </style>
</head>
<body>
  <h1>TinyLink</h1>
  <p>No redirect URL configured yet.</p>
  <p><a href="/admin">Go to admin</a> to set one.</p>
</body>
</html>
`;

module.exports = async (req, res) => {
  const parsedUrl = url.parse(req.url, true);
  const path = parsedUrl.pathname;

  // GET / - Redirect to target
  if (path === '/' && req.method === 'GET') {
    if (targetUrl) {
      res.writeHead(302, { Location: targetUrl });
      res.end();
    } else {
      res.writeHead(200, { 'Content-Type': 'text/html' });
      res.end(setupPage);
    }
    return;
  }

  // GET /admin - Show admin form
  if (path === '/admin' && req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'text/html' });
    res.end(adminPage(targetUrl));
    return;
  }

  // POST /admin - Update URL via form
  if (path === '/admin' && req.method === 'POST') {
    const body = req.body || {};
    if (body.password !== ADMIN_PASSWORD) {
      res.writeHead(200, { 'Content-Type': 'text/html' });
      res.end(adminPage(targetUrl, 'Invalid password'));
      return;
    }
    targetUrl = body.url;
    res.writeHead(200, { 'Content-Type': 'text/html' });
    res.end(adminPage(targetUrl, 'URL updated successfully!'));
    return;
  }

  // GET /api/url - Get current URL
  if (path === '/api/url' && req.method === 'GET') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ url: targetUrl }));
    return;
  }

  // POST /api/url - Set URL via API
  if (path === '/api/url' && req.method === 'POST') {
    const authHeader = req.headers['x-admin-password'] || req.headers['authorization'];
    if (authHeader !== ADMIN_PASSWORD) {
      res.writeHead(401, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'Unauthorized' }));
      return;
    }
    const body = req.body || {};
    if (!body.url) {
      res.writeHead(400, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'Missing url field' }));
      return;
    }
    targetUrl = body.url;
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ success: true, url: targetUrl }));
    return;
  }

  // 404
  res.writeHead(404, { 'Content-Type': 'text/plain' });
  res.end('Not found');
};
