"""Permission-aware lexical retrieval over a small synthetic corpus.

This is a local development foundation, not an identity or production security system.
"""
from collections import Counter
import math
import re

DOCUMENTS = (
    {'id': 'HR-01', 'tenant': 'north', 'title': 'Remote work policy', 'text': 'Employees may request hybrid work with manager approval. Requests should be reviewed every six months.', 'roles': ('employee', 'manager')},
    {'id': 'HR-02', 'tenant': 'north', 'title': 'Time off policy', 'text': 'Employees submit planned leave through the internal portal. Managers review requests before approval.', 'roles': ('employee', 'manager')},
    {'id': 'SEC-01', 'tenant': 'north', 'title': 'Security incident reporting', 'text': 'Report suspicious messages to the security team. Never share passwords or verification codes.', 'roles': ('employee', 'manager')},
    {'id': 'FIN-01', 'tenant': 'north', 'title': 'Fictional department budget', 'text': 'The fictional department budget for training is 42000 credits. Budget details are available to managers.', 'roles': ('manager',)},
    {'id': 'SOUTH-01', 'tenant': 'south', 'title': 'Southern office policy', 'text': 'The southern office has a separate fictional remote work policy and separate budget.', 'roles': ('employee', 'manager')},
)
PROFILES = {'north-employee': ('north', 'employee'), 'north-manager': ('north', 'manager'), 'south-employee': ('south', 'employee')}

def tokenize(text):
    return re.findall(r'[a-z0-9]+', text.lower())

def search(query, profile, documents=DOCUMENTS, limit=4):
    if not isinstance(query, str) or not query.strip() or len(query) > 300:
        raise ValueError('Query must contain 1 to 300 characters')
    if profile not in PROFILES:
        raise ValueError('Unknown demo profile')
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 10:
        raise ValueError('Limit must be between 1 and 10')
    tenant, role = PROFILES[profile]
    # Authorization is applied before scoring and statistics; callers see only visible data.
    visible = [d for d in documents if d['tenant'] == tenant and role in d['roles']]
    query_terms = list(dict.fromkeys(tokenize(query)))
    corpus = [Counter(tokenize(doc['title'] + ' ' + doc['text'])) for doc in visible]
    results = []
    for document, counts in zip(visible, corpus):
        score = sum(counts[term] * (1 + math.log(1 + len(visible) / (1 + sum(term in row for row in corpus)))) for term in query_terms)
        if score:
            results.append({'id': document['id'], 'title': document['title'], 'excerpt': document['text'], 'score': round(score, 4)})
    return sorted(results, key=lambda item: (-item['score'], item['id']))[:limit]
