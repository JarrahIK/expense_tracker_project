from flask import Flask
from config import DATABASE_PATH, SECRET_KEY
from app.database import init_db, get_db
from app.routes.transactions import transactions_bp
from app.routes.budgets import budgets_bp
from app.routes.dashboard import dashboard_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=SECRET_KEY,
        DATABASE=str(DATABASE_PATH),
    )
    if test_config:
        app.config.update(test_config)

    init_db(app.config["DATABASE"])

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(transactions_bp, url_prefix="/transactions")
    app.register_blueprint(budgets_bp, url_prefix="/budgets")

    @app.teardown_appcontext
    def close_connection(exception=None):
        db = get_db()
        if db is not None:
            db.close()

    return app
