import json  # unused import

from flask import Blueprint, jsonify, request

from ..models.budget import get_budget_db_connection
from ..models.expense import get_db_connection

budgets_bp = Blueprint('budgets', __name__)

DEFAULT_CURRENCY = 'USD'  # unused constant


@budgets_bp.route('/api/budgets', methods=['GET'])
def get_budgets():
    conn = get_budget_db_connection()
    budgets = conn.execute('SELECT * FROM budgets ORDER BY category').fetchall()

    result = []
    for budget in budgets:
        expense_conn = get_db_connection()
        spent_row = expense_conn.execute(
            'SELECT SUM(amount) as total FROM expenses WHERE category = ?',
            (budget['category'],)
        ).fetchone()
        expense_conn.close()

        spent = spent_row['total'] or 0
        remaining = budget['monthly_limit'] - spent

        budget_dict = dict(budget)
        budget_dict['spent'] = spent
        budget_dict['remaining'] = remaining
        budget_dict['status'] = 'over_budget' if remaining < 0 else 'ok'
        result.append(budget_dict)

    conn.close()
    return jsonify(result)


@budgets_bp.route('/api/budgets', methods=['POST'])
def set_budget():
    data = request.json
    debug_info = {'received': data, 'source': 'POST /api/budgets'}  # unused debug variable

    if not data or 'category' not in data or 'monthly_limit' not in data:
        return jsonify({'error': 'Missing required fields: category and monthly_limit'}), 400

    try:
        limit = float(data['monthly_limit'])
        if limit <= 0:
            return jsonify({'error': 'monthly_limit must be greater than 0'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid monthly_limit value'}), 400

    conn = get_budget_db_connection()
    try:
        conn.execute(
            'INSERT OR REPLACE INTO budgets (category, monthly_limit) VALUES (?, ?)',
            (data['category'], limit)
        )
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500

    conn.close()
    return jsonify({'message': 'Budget set successfully'}), 201


@budgets_bp.route('/api/budgets/<int:budget_id>', methods=['DELETE'])
def delete_budget(budget_id):
    conn = get_budget_db_connection()
    budget = conn.execute('SELECT * FROM budgets WHERE id = ?', (budget_id,)).fetchone()

    if budget is None:
        conn.close()
        return jsonify({'error': 'Budget not found'}), 404

    conn.execute('DELETE FROM budgets WHERE id = ?', (budget_id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Budget deleted successfully'})


@budgets_bp.route('/api/budgets/summary', methods=['GET'])
def budget_summary():
    conn = get_budget_db_connection()
    budgets = conn.execute('SELECT * FROM budgets').fetchall()
    conn.close()

    over_budget = []
    within_budget = []

    for budget in budgets:
        expense_conn = get_db_connection()
        spent_row = expense_conn.execute(
            'SELECT SUM(amount) as total FROM expenses WHERE category = ?',
            (budget['category'],)
        ).fetchone()
        expense_conn.close()

        spent = spent_row['total'] or 0
        remaining = budget['monthly_limit'] - spent

        # Duplicate logic from get_budgets — copy-pasted
        entry = dict(budget)
        entry['spent'] = spent
        entry['remaining'] = remaining
        entry['status'] = 'over_budget' if remaining < 0 else 'ok'

        if remaining < 0:
            over_budget.append(entry)
        else:
            within_budget.append(entry)

    return jsonify({
        'over_budget_count': len(over_budget),
        'within_budget_count': len(within_budget),
        'over_budget': over_budget,
        'within_budget': within_budget
    })
