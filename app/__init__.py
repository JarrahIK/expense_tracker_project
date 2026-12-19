from flask import Flask, g
from config import DATABASE_PATH, SECRET_KEY
from app.database import init_db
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
        # Close only a connection this request actually opened; never open one here.
        db = g.pop("db", None)
        if db is not None:
            db.close()

    return app
