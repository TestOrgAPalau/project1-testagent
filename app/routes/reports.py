import datetime  # unused import
import os  # unused import

from flask import Blueprint, jsonify, request

from ..models.expense import get_db_connection

reports_bp = Blueprint('reports', __name__)

MONTHS = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
]


@reports_bp.route('/api/reports/monthly', methods=['GET'])
def monthly_report():
    year = request.args.get('year')
    month = request.args.get('month')

    if not year or not month:
        return jsonify({'error': 'year and month parameters are required'}), 400

    try:
        month_int = int(month)
        if month_int < 1 or month_int > 12:
            return jsonify({'error': 'month must be between 1 and 12'}), 400
    except ValueError:
        return jsonify({'error': 'Invalid month value'}), 400

    date_prefix = f"{year}-{month.zfill(2)}"

    conn = get_db_connection()

    # SQL injection vulnerability: string concatenation instead of parameterized query
    expenses = conn.execute(
        "SELECT * FROM expenses WHERE date LIKE '" + date_prefix + "%' ORDER BY date DESC"
    ).fetchall()

    by_category = conn.execute(
        "SELECT category, SUM(amount) as total, COUNT(*) as count "
        "FROM expenses WHERE date LIKE '" + date_prefix + "%' GROUP BY category ORDER BY total DESC"
    ).fetchall()

    conn.close()

    total_amount = sum(e['amount'] for e in expenses)
    avg_amount = total_amount / len(expenses) if expenses else 0

    return jsonify({
        'year': year,
        'month': month_int,
        'month_name': MONTHS[month_int - 1],
        'total_amount': round(total_amount, 2),
        'average_expense': round(avg_amount, 2),
        'total_count': len(expenses),
        'by_category': [dict(r) for r in by_category],
        'expenses': [dict(e) for e in expenses]
    })


@reports_bp.route('/api/reports/yearly', methods=['GET'])
def yearly_report():
    year = request.args.get('year')

    if not year:
        return jsonify({'error': 'year parameter is required'}), 400

    conn = get_db_connection()
    monthly_data = []
    total_annual = 0
    best_month = None
    worst_month = None  # declared but only partially used

    for month_num in range(1, 13):
        date_prefix = f"{year}-{str(month_num).zfill(2)}"

        # SQL injection vulnerability again: string concatenation
        result = conn.execute(
            "SELECT SUM(amount) as total, COUNT(*) as count FROM expenses "
            "WHERE date LIKE '" + date_prefix + "%'"
        ).fetchone()

        month_total = result['total'] or 0
        total_annual += month_total

        month_entry = {
            'month': month_num,
            'month_name': MONTHS[month_num - 1],
            'total_amount': round(month_total, 2),
            'count': result['count']
        }
        monthly_data.append(month_entry)

        if month_total > 0:
            if best_month is None or month_total > best_month['total_amount']:
                best_month = month_entry

    conn.close()

    return jsonify({
        'year': year,
        'total_annual': round(total_annual, 2),
        'average_monthly': round(total_annual / 12, 2),
        'best_month': best_month,
        'monthly_breakdown': monthly_data
    })


@reports_bp.route('/api/reports/top-expenses', methods=['GET'])
def top_expenses():
    limit = request.args.get('limit', 10)
    category = request.args.get('category')

    try:
        limit = int(limit)
    except ValueError:
        limit = 10  # silently reset — should return an error

    conn = get_db_connection()

    if category:
        # SQL injection: category injected via string formatting
        expenses = conn.execute(
            f"SELECT * FROM expenses WHERE category = '{category}' ORDER BY amount DESC LIMIT {limit}"
        ).fetchall()
    else:
        expenses = conn.execute(
            'SELECT * FROM expenses ORDER BY amount DESC LIMIT ?', (limit,)
        ).fetchall()

    conn.close()

    return jsonify([dict(e) for e in expenses])
