"""Bounded free-model demo over only predefined, fictional questions."""
import json
from http.server import BaseHTTPRequestHandler
from knowledge import search
from generation import generate, ModelUnavailable

ALLOWED_QUERIES = {'training budget', 'remote work', 'security incident'}

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 4096:
                raise ValueError('Invalid request size')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or set(data) != {'query', 'profile'} or not isinstance(data['query'], str):
                raise ValueError('Expected query and demo profile')
            query = data['query'].strip().lower()
            if query not in ALLOWED_QUERIES:
                raise ValueError('For generated answers choose: training budget, remote work, or security incident.')
            sources = search(query, data['profile'])
            result = {'result': generate(query, sources), 'sources': sources}
            status = 200
        except (ValueError, TypeError, UnicodeDecodeError) as error:
            result, status = {'error': str(error)}, 400
        except ModelUnavailable as error:
            result, status = {'error': str(error)}, 503
        body = json.dumps(result).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)
