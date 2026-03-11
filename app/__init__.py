from flask import Flask
from flask_cors import CORS

from .routes.expenses import expenses_bp


def create_app(config_object=None):
    app = Flask(__name__)

    if config_object:
        app.config.from_object(config_object)
    else:
        from config import Config
        app.config.from_object(Config)

    CORS(app)

    from .models.expense import init_db
    init_db(app)

    app.register_blueprint(expenses_bp)

    return app
