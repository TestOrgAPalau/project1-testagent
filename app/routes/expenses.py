from flask import Blueprint, jsonify, render_template, request

from ..models.expense import get_db_connection

expenses_bp = Blueprint('expenses', __name__)


@expenses_bp.route('/')
def index():
    return render_template('index.html')


@expenses_bp.route('/api/expenses', methods=['GET'])
def get_expenses():
    conn = get_db_connection()
    expenses = conn.execute('SELECT * FROM expenses ORDER BY date DESC').fetchall()
    conn.close()
    return jsonify([dict(exp) for exp in expenses])


@expenses_bp.route('/api/expenses', methods=['POST'])
def add_expense():
    data = request.json

    if not data or not all(k in data for k in ['description', 'amount', 'category', 'date']):
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        amount = float(data['amount'])
        if amount <= 0:
            return jsonify({'error': 'Amount must be greater than 0'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid amount'}), 400

    conn = get_db_connection()
    cursor = conn.execute(
        'INSERT INTO expenses (description, amount, category, date) VALUES (?, ?, ?, ?)',
        (data['description'], amount, data['category'], data['date'])
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()

    return jsonify({'id': new_id, 'message': 'Expense added successfully'}), 201


@expenses_bp.route('/api/expenses/<int:expense_id>', methods=['GET'])
def get_expense(expense_id):
    conn = get_db_connection()
    expense = conn.execute('SELECT * FROM expenses WHERE id = ?', (expense_id,)).fetchone()
    conn.close()

    if expense is None:
        return jsonify({'error': 'Expense not found'}), 404

    return jsonify(dict(expense))


@expenses_bp.route('/api/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    data = request.json

    conn = get_db_connection()
    expense = conn.execute('SELECT * FROM expenses WHERE id = ?', (expense_id,)).fetchone()

    if expense is None:
        conn.close()
        return jsonify({'error': 'Expense not found'}), 404

    description = data.get('description', expense['description'])
    category = data.get('category', expense['category'])
    date = data.get('date', expense['date'])
    amount = data.get('amount', expense['amount'])

    try:
        amount = float(amount)
        if amount <= 0:
            conn.close()
            return jsonify({'error': 'Amount must be greater than 0'}), 400
    except ValueError:
        conn.close()
        return jsonify({'error': 'Invalid amount'}), 400

    conn.execute(
        'UPDATE expenses SET description = ?, amount = ?, category = ?, date = ? WHERE id = ?',
        (description, amount, category, date, expense_id)
    )
    conn.commit()
    conn.close()

    return jsonify({'message': 'Expense updated successfully'})


@expenses_bp.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    conn = get_db_connection()
    expense = conn.execute('SELECT * FROM expenses WHERE id = ?', (expense_id,)).fetchone()

    if expense is None:
        conn.close()
        return jsonify({'error': 'Expense not found'}), 404

    conn.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
    conn.commit()
    conn.close()

    return jsonify({'message': 'Expense deleted successfully'})


@expenses_bp.route('/api/expenses/summary/stats', methods=['GET'])
def get_summary():
    conn = get_db_connection()
    total = conn.execute('SELECT SUM(amount) as total FROM expenses').fetchone()
    count = conn.execute('SELECT COUNT(*) as count FROM expenses').fetchone()

    by_category = conn.execute(
        'SELECT category, SUM(amount) as total, COUNT(*) as count FROM expenses GROUP BY category'
    ).fetchall()

    conn.close()

    return jsonify({
        'total_amount': total['total'] or 0,
        'total_count': count['count'] or 0,
        'by_category': [dict(row) for row in by_category]
    })


@expenses_bp.route('/api/expenses/filter', methods=['GET'])
def filter_expenses():
    category = request.args.get('category')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    q = request.args.get('q')
    min_amount = request.args.get('min_amount')
    max_amount = request.args.get('max_amount')

    query = 'SELECT * FROM expenses WHERE 1=1'
    params = []

    if category:
        query += ' AND category = ?'
        params.append(category)

    if start_date:
        query += ' AND date >= ?'
        params.append(start_date)

    if end_date:
        query += ' AND date <= ?'
        params.append(end_date)

    if q:
        query += ' AND description LIKE ?'
        params.append(f'%{q}%')

    if min_amount:
        try:
            query += ' AND amount >= ?'
            params.append(float(min_amount))
        except ValueError:
            return jsonify({'error': 'Invalid min_amount'}), 400

    if max_amount:
        try:
            query += ' AND amount <= ?'
            params.append(float(max_amount))
        except ValueError:
            return jsonify({'error': 'Invalid max_amount'}), 400

    query += ' ORDER BY date DESC'

    conn = get_db_connection()
    expenses = conn.execute(query, params).fetchall()
    conn.close()

    return jsonify([dict(exp) for exp in expenses])


@expenses_bp.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    categories = conn.execute(
        'SELECT DISTINCT category FROM expenses ORDER BY category'
    ).fetchall()
    conn.close()
    return jsonify([row['category'] for row in categories])
