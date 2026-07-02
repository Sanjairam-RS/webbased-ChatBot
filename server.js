const http = require('http');
const fs   = require('fs');
const path = require('path');

const PORT = parseInt(process.argv[2] || '3000', 10);
const ROOT = path.join(__dirname);

// MIME types
const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css':  'text/css',
  '.js':   'text/javascript',
  '.json': 'application/json',
  '.png':  'image/png',
  '.jpg':  'image/jpeg',
  '.svg':  'image/svg+xml',
  '.ico':  'image/x-icon',
};

// Create server
const server = http.createServer((req, res) => {
  console.log(`${req.method} ${req.url}`);

  const url = new URL(req.url, `http://${req.headers.host}`);
  const pathname = url.pathname;

  // =========================
  // ✅ OPTIONAL API ROUTE
  // =========================
  if (pathname === '/api/hello') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ message: 'Hello from Node server' }));
    return;
  }

  // =========================
  // ✅ STATIC FILE SERVING
  // =========================
  let urlPath = pathname === '/' ? '/index.html' : pathname;
  const filePath = path.join(ROOT, urlPath);

  // 🚫 Prevent directory traversal
  if (!filePath.startsWith(ROOT)) {
    res.writeHead(403);
    res.end('Forbidden');
    return;
  }

  fs.readFile(filePath, (err, data) => {
    if (err) {
      res.writeHead(404, { 'Content-Type': 'text/plain' });
      res.end('404 Not Found');
      return;
    }

    const ext  = path.extname(filePath);
    const mime = MIME[ext] || 'application/octet-stream';

    res.writeHead(200, {
      'Content-Type': mime,
      'Cache-Control': 'no-cache'
    });

    res.end(data);
  });
});

// Start server
server.listen(PORT, () => {
  console.log(`\n🦙 LLAMA·chat frontend`);
  console.log(`➜ http://localhost:${PORT}\n`);
  console.log(`⚡ FastAPI WebSocket should run at:`);
  console.log(`   ws://localhost:8000/lamachat\n`);
});