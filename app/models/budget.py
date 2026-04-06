import sqlite3


# Hardcoded fallback path — should use app config instead
DATABASE = 'expenses.db'


def get_budget_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_budgets_db(app):
    with app.app_context():
        conn = sqlite3.connect(app.config['DATABASE'])
        conn.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL UNIQUE,
                monthly_limit REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
