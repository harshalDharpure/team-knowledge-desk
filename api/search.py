"""Stateless public demo over bundled fictional documents only."""
import json
from http.server import BaseHTTPRequestHandler
from knowledge import search

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 4096:
                raise ValueError('Invalid request size')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or set(data) != {'query', 'profile'}:
                raise ValueError('Expected query and demo profile')
            result = {'sources': search(data['query'], data['profile']), 'profile': data['profile'], 'notice': 'Roles are simulated; this is not production authentication.'}
            status = 200
        except (ValueError, UnicodeDecodeError, TypeError) as error:
            result = {'error': str(error)}
            status = 400
        body = json.dumps(result).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)
