"""Local-only HTTP server for the Team Knowledge Desk prototype."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from knowledge import search
from generation import generate, ModelUnavailable

ROOT = Path(__file__).resolve().parent

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, value, mime='application/json; charset=utf-8'):
        body = value if isinstance(value, bytes) else json.dumps(value).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self'; script-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        assets = {'/': ('index.html', 'text/html'), '/style.css': ('style.css', 'text/css'), '/app.js': ('app.js', 'text/javascript')}
        if self.path not in assets:
            return self.reply(404, {'error': 'Not found'})
        name, mime = assets[self.path]
        self.reply(200, (ROOT / name).read_bytes(), mime + '; charset=utf-8')

    def do_POST(self):
        if self.path not in ('/api/search', '/api/answer'):
            return self.reply(404, {'error': 'Not found'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 4096:
                raise ValueError('Invalid request size')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or set(data) != {'query', 'profile'}:
                raise ValueError('Expected query and demo profile')
            documents = search(data['query'], data['profile'])
            if self.path == '/api/answer':
                result = generate(data['query'], documents)
                return self.reply(200, {'result': result, 'sources': documents})
            return self.reply(200, {'sources': documents, 'profile': data['profile'], 'notice': 'Roles are simulated; this is not production authentication.'})
        except (ValueError, UnicodeDecodeError, TypeError) as error:
            self.reply(400, {'error': str(error)})
        except ModelUnavailable as error:
            self.reply(503, {'error': str(error)})

if __name__ == '__main__':
    print('Team Knowledge Desk: http://127.0.0.1:8010', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8010), Handler).serve_forever()
