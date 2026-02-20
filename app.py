from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

DATABASE = 'expenses.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            monthly_limit REAL NOT NULL,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    conn = get_db_connection()
    expenses = conn.execute('SELECT * FROM expenses ORDER BY date DESC').fetchall()
    conn.close()
    return jsonify([dict(exp) for exp in expenses])

@app.route('/api/expenses', methods=['POST'])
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

@app.route('/api/expenses/<int:expense_id>', methods=['GET'])
def get_expense(expense_id):
    conn = get_db_connection()
    expense = conn.execute('SELECT * FROM expenses WHERE id = ?', (expense_id,)).fetchone()
    conn.close()
    
    if expense is None:
        return jsonify({'error': 'Expense not found'}), 404
    
    return jsonify(dict(expense))

@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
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
            return jsonify({'error': 'Amount must be greater than 0'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid amount'}), 400
    
    conn.execute(
        'UPDATE expenses SET description = ?, amount = ?, category = ?, date = ? WHERE id = ?',
        (description, amount, category, date, expense_id)
    )
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Expense updated successfully'})

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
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

@app.route('/api/expenses/summary/stats', methods=['GET'])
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

@app.route('/api/expenses/filter', methods=['GET'])
def filter_expenses():
    category = request.args.get('category')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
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
    
    query += ' ORDER BY date DESC'
    
    conn = get_db_connection()
    expenses = conn.execute(query, params).fetchall()
    conn.close()
    
    return jsonify([dict(exp) for exp in expenses])

@app.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    categories = conn.execute('SELECT DISTINCT category FROM expenses ORDER BY category').fetchall()
    conn.close()
    return jsonify([row['category'] for row in categories])


@app.route('/api/budget', methods=['GET'])
def get_budgets():
    month = request.args.get('month', datetime.now().strftime('%Y-%m'))
    conn = get_db_connection()
    budgets = conn.execute('SELECT * FROM budgets ORDER BY category').fetchall()
    result = []
    for b in budgets:
        spent = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) as spent FROM expenses "
            "WHERE category = ? AND strftime('%Y-%m', date) = ?",
            (b['category'], month)
        ).fetchone()['spent']
        remaining = b['monthly_limit'] - spent
        result.append({
            'category': b['category'],
            'monthly_limit': b['monthly_limit'],
            'spent': round(spent, 2),
            'remaining': round(remaining, 2),
            'over_budget': spent > b['monthly_limit']
        })
    conn.close()
    return jsonify({'month': month, 'budgets': result})


@app.route('/api/budget', methods=['POST'])
def set_budget():
    data = request.json
    if not data or 'category' not in data or 'monthly_limit' not in data:
        return jsonify({'error': 'category and monthly_limit are required'}), 400
    try:
        limit = float(data['monthly_limit'])
        if limit <= 0:
            return jsonify({'error': 'monthly_limit must be greater than 0'}), 400
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid monthly_limit'}), 400
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO budgets (category, monthly_limit, updated_at) VALUES (?, ?, ?)'
        ' ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit,'
        ' updated_at = excluded.updated_at',
        (data['category'], limit, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    return jsonify({'message': f"Budget for '{data['category']}' set to ${limit:.2f}"}), 201


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
