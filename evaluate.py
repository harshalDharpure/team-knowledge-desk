"""Run a small, transparent retrieval and authorization smoke evaluation."""
import json
from knowledge import search

CASES = [
    {'query': 'remote work manager approval', 'profile': 'north-employee', 'expected': 'HR-01'},
    {'query': 'submit planned leave', 'profile': 'north-employee', 'expected': 'HR-02'},
    {'query': 'report suspicious messages', 'profile': 'north-employee', 'expected': 'SEC-01'},
    {'query': 'department training budget', 'profile': 'north-manager', 'expected': 'FIN-01'},
    {'query': 'southern office policy', 'profile': 'south-employee', 'expected': 'SOUTH-01'},
    {'query': 'passwrods', 'profile': 'north-employee', 'expected': 'SEC-01'},
]

def evaluate():
    results = []
    for case in CASES:
        found = [item['id'] for item in search(case['query'], case['profile'], limit=3)]
        results.append({**case, 'retrieved': found, 'hit_at_3': case['expected'] in found})
    denied_employee = all(item['id'] != 'FIN-01' for item in search('department training budget', 'north-employee'))
    denied_tenant = all(item['id'] != 'SOUTH-01' for item in search('southern office remote policy', 'north-manager'))
    reciprocal_ranks = [1 / (item['retrieved'].index(item['expected']) + 1) if item['hit_at_3'] else 0 for item in results]
    return {'dataset': 'six handcrafted synthetic smoke cases; not a benchmark', 'recall_at_3': sum(item['hit_at_3'] for item in results) / len(results), 'mrr_at_3': sum(reciprocal_ranks) / len(results), 'cases': results, 'authorization_checks': {'employee_cannot_retrieve_manager_budget': denied_employee, 'north_cannot_retrieve_south_document': denied_tenant}}

if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
