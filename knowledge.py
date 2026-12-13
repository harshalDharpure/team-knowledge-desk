"""Permission-aware dual lexical retrieval over a small synthetic corpus.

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

def trigrams(word):
    return {word[i:i+3] for i in range(len(word)-2)}

def fuzzy_similarity(query_term, document_terms):
    """Best character-trigram Dice similarity; lexical typo tolerance, not semantics."""
    query_grams = trigrams(query_term)
    if not query_grams:
        return 0.0
    best = 0.0
    for term in document_terms:
        grams = trigrams(term)
        if grams:
            best = max(best, 2 * len(query_grams & grams) / (len(query_grams) + len(grams)))
    return best if best >= 0.4 else 0.0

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
    lengths = [sum(counts.values()) for counts in corpus]
    average_length = sum(lengths) / len(lengths) if lengths else 0
    exact_scores, fuzzy_scores = [], []
    for counts, length in zip(corpus, lengths):
        exact = 0.0
        for term in query_terms:
            frequency = counts[term]
            if not frequency:
                continue
            document_frequency = sum(term in row for row in corpus)
            inverse_frequency = math.log(1 + (len(corpus) - document_frequency + 0.5) / (document_frequency + 0.5))
            denominator = frequency + 1.2 * (0.25 + 0.75 * length / average_length)
            exact += inverse_frequency * frequency * 2.2 / denominator
        exact_scores.append(exact)
        fuzzy_scores.append(sum(fuzzy_similarity(term, counts) for term in query_terms))

    def ranking(scores):
        return {index: rank for rank, index in enumerate(sorted((i for i, value in enumerate(scores) if value > 0), key=lambda i: (-scores[i], visible[i]['id'])), 1)}

    exact_ranks, fuzzy_ranks = ranking(exact_scores), ranking(fuzzy_scores)
    results = []
    for index, document in enumerate(visible):
        score = sum(1 / (60 + ranks[index]) for ranks in (exact_ranks, fuzzy_ranks) if index in ranks)
        if score:
            channels = (['keyword'] if index in exact_ranks else []) + (['typo-tolerant'] if index in fuzzy_ranks else [])
            results.append({'id': document['id'], 'title': document['title'], 'excerpt': document['text'], 'score': round(score, 6), 'match_channels': channels})
    return sorted(results, key=lambda item: (-item['score'], item['id']))[:limit]
