import pytest
import json
import sys
import os
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import app as application


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    application.DATABASE = db_path
    application.app.config['TESTING'] = True
    application.init_db()
    with application.app.test_client() as client:
        yield client
    os.close(db_fd)
    os.unlink(db_path)


def test_set_budget(client):
    response = client.post('/api/budget', json={'category': 'Food', 'monthly_limit': 300})
    assert response.status_code == 201
    data = json.loads(response.data)
    assert 'Food' in data['message']


def test_get_budgets_empty(client):
    response = client.get('/api/budget')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'budgets' in data
    assert data['budgets'] == []


def test_get_budgets_shows_spending(client):
    client.post('/api/budget', json={'category': 'Food', 'monthly_limit': 300})
    client.post('/api/expenses', json={
        'description': 'Groceries', 'amount': 50, 'category': 'Food', 'date': '2026-02-10'
    })
    response = client.get('/api/budget?month=2026-02')
    data = json.loads(response.data)
    budget = next(b for b in data['budgets'] if b['category'] == 'Food')
    assert budget['spent'] == 50.0
    assert budget['remaining'] == 250.0
    assert budget['over_budget'] is False


def test_over_budget_flag(client):
    client.post('/api/budget', json={'category': 'Entertainment', 'monthly_limit': 20})
    client.post('/api/expenses', json={
        'description': 'Concert', 'amount': 80, 'category': 'Entertainment', 'date': '2026-02-15'
    })
    response = client.get('/api/budget?month=2026-02')
    data = json.loads(response.data)
    budget = next(b for b in data['budgets'] if b['category'] == 'Entertainment')
    assert budget['over_budget'] is True


def test_set_budget_invalid_limit(client):
    response = client.post('/api/budget', json={'category': 'Food', 'monthly_limit': -100})
    assert response.status_code == 400


def test_set_budget_missing_fields(client):
    response = client.post('/api/budget', json={'category': 'Food'})
    assert response.status_code == 400


def test_update_budget(client):
    client.post('/api/budget', json={'category': 'Food', 'monthly_limit': 200})
    client.post('/api/budget', json={'category': 'Food', 'monthly_limit': 500})
    response = client.get('/api/budget')
    data = json.loads(response.data)
    food_budgets = [b for b in data['budgets'] if b['category'] == 'Food']
    assert len(food_budgets) == 1
    assert food_budgets[0]['monthly_limit'] == 500
