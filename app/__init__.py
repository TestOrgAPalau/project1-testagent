from flask import Flask
from flask_cors import CORS

from .routes.expenses import expenses_bp
from .routes.budgets import budgets_bp
from .routes.reports import reports_bp


def create_app(config_object=None):
    app = Flask(__name__)

    if config_object:
        app.config.from_object(config_object)
    else:
        from config import Config
        app.config.from_object(Config)

    CORS(app)

    from .models.expense import init_db
    from .models.budget import init_budgets_db
    init_db(app)
    init_budgets_db(app)

    app.register_blueprint(expenses_bp)
    app.register_blueprint(budgets_bp)
    app.register_blueprint(reports_bp)

    return app
