import io
import json
import os
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from app import Handler
from generation import generate, ModelUnavailable
from knowledge import DOCUMENTS, search
from evaluate import evaluate
from api.search import handler as PublicSearch
from api.answer import handler as PublicAnswer

class RetrievalTests(unittest.TestCase):
    def test_roles_and_tenants_are_filtered_before_retrieval(self):
        self.assertNotIn('FIN-01', [d['id'] for d in search('training budget', 'north-employee')])
        self.assertIn('FIN-01', [d['id'] for d in search('training budget', 'north-manager')])
        self.assertNotIn('SOUTH-01', [d['id'] for d in search('southern office', 'north-manager')])

    def test_hidden_documents_do_not_change_visible_ranking(self):
        original = search('remote work policy', 'north-employee')
        hidden = {'id': 'HIDDEN', 'tenant': 'north', 'title': 'remote work policy', 'text': 'remote work policy', 'roles': ('manager',)}
        self.assertEqual(original, search('remote work policy', 'north-employee', documents=DOCUMENTS + (hidden,)))

    def test_bad_profile_and_query_rejected(self):
        for query, profile in [('', 'north-employee'), ('x' * 301, 'north-employee'), ('test', 'admin')]:
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                search(query, profile)

    def test_smoke_evaluation(self):
        report = evaluate()
        self.assertEqual(report['recall_at_3'], 1.0)
        self.assertTrue(all(report['authorization_checks'].values()))

    def test_typo_tolerant_search_remains_permission_filtered(self):
        result = search('passwrods', 'north-employee')
        self.assertTrue(any(item['id'] == 'SEC-01' and 'typo-tolerant' in item['match_channels'] for item in result))
        self.assertNotIn('FIN-01', [item['id'] for item in search('budjet training', 'north-employee')])

class ModelTests(unittest.TestCase):
    def test_missing_model_reports_unavailable(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(ModelUnavailable):
            generate('question', [])

    def test_provider_receives_only_supplied_sources(self):
        environment = {'TKD_MODEL_API_KEY': 'test-only'}
        response = json.dumps({'choices': [{'message': {'content': 'Remote work requires approval [HR-01].'}}]}).encode()
        with patch.dict(os.environ, environment, clear=True), patch('generation.build_opener') as mock:
            mock.return_value.open.return_value = io.BytesIO(response)
            result = generate('remote work', [{'id': 'HR-01', 'title': 'Policy', 'excerpt': 'Manager approval.'}])
            request = mock.return_value.open.call_args.args[0]
            self.assertIn('HR-01', request.data.decode())
            self.assertEqual(json.loads(request.data)['model'], 'openrouter/free')
            self.assertEqual(request.full_url, 'https://openrouter.ai/api/v1/chat/completions')
            self.assertEqual(result['citations'], ['HR-01'])

    def test_model_cannot_cite_unretrieved_sources(self):
        response = json.dumps({'choices': [{'message': {'content': 'Claim [SECRET-01].'}}]}).encode()
        with patch.dict(os.environ, {'TKD_MODEL_API_KEY': 'test-only'}, clear=True), patch('generation.build_opener') as mock:
            mock.return_value.open.return_value = io.BytesIO(response)
            with self.assertRaises(ModelUnavailable):
                generate('question', [{'id': 'HR-01', 'title': 'Policy', 'excerpt': 'Fictional text.'}])

class HttpTests(unittest.TestCase):
    def test_http_search_and_unconfigured_answer(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f'http://127.0.0.1:{server.server_port}'
            body = json.dumps({'query': 'training budget', 'profile': 'north-employee'}).encode()
            with urllib.request.urlopen(urllib.request.Request(base + '/api/search', data=body)) as response:
                self.assertNotIn('FIN-01', [d['id'] for d in json.load(response)['sources']])
            with patch.dict(os.environ, {}, clear=True), self.assertRaises(urllib.error.HTTPError) as error:
                urllib.request.urlopen(urllib.request.Request(base + '/api/answer', data=body))
            self.assertEqual(error.exception.code, 503)
        finally:
            server.shutdown(); server.server_close(); thread.join()

    def test_public_handlers_enforce_simulated_scope_and_disable_generation(self):
        for handler, expected_status in [(PublicSearch, 200), (PublicAnswer, 503)]:
            server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                body = json.dumps({'query': 'training budget', 'profile': 'north-employee'}).encode()
                request = urllib.request.Request(f'http://127.0.0.1:{server.server_port}/api/test', data=body)
                with patch.dict(os.environ, {}, clear=True):
                    if expected_status == 200:
                        with urllib.request.urlopen(request) as response:
                            self.assertNotIn('FIN-01', [d['id'] for d in json.load(response)['sources']])
                    else:
                        with self.assertRaises(urllib.error.HTTPError) as error:
                            urllib.request.urlopen(request)
                        self.assertEqual(error.exception.code, expected_status)
            finally:
                server.shutdown(); server.server_close(); thread.join()

    def test_public_generation_is_bounded_and_uses_filtered_sources(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), PublicAnswer)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f'http://127.0.0.1:{server.server_port}/api/answer'
            with patch('api.answer.generate', return_value={'answer': 'Review [HR-01]', 'citations': ['HR-01']}) as model:
                body = json.dumps({'query': 'remote work', 'profile': 'north-employee'}).encode()
                with urllib.request.urlopen(urllib.request.Request(url, data=body)) as response:
                    self.assertEqual(json.load(response)['result']['citations'], ['HR-01'])
                self.assertTrue(all(item['id'] != 'FIN-01' for item in model.call_args.args[1]))
                bad = json.dumps({'query': 'arbitrary input', 'profile': 'north-employee'}).encode()
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(urllib.request.Request(url, data=bad))
                self.assertEqual(error.exception.code, 400)
        finally:
            server.shutdown(); server.server_close(); thread.join()

if __name__ == '__main__':
    unittest.main()
