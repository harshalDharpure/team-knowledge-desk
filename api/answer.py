"""Public inference stays disabled until access controls and quotas exist."""
import json
from http.server import BaseHTTPRequestHandler

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.dumps({'error': 'Answer generation is disabled in the public demo. Run locally with a configured provider to experiment.'}).encode()
        self.send_response(503)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)
