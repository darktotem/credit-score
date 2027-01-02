
from flask_migrate import Migrate
from dotenv import load_dotenv
from flask import Flask, jsonify
from sqlalchemy import text

load_dotenv()

try:
    from server.config import Config
    from server.controllers.auth_controller import auth_bp
    from server.controllers.gm_controller import gm_bp
    from server.models import db
except ModuleNotFoundError:
    from config import Config
    from controllers.auth_controller import auth_bp
    from controllers.gm_controller import gm_bp
    from models import db


def create_app(config_class=Config, test_config=None):
    app = Flask(__name__)
    app.config.from_object(config_class)

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    migrate = Migrate()
    migrate.init_app(app, db)

    # Import models so SQLAlchemy metadata includes all tables before create_all.
    try:
        from server.models.user import User
        from server.models.audit_log import AuditLog
        from server.models.consumer import Consumer
        from server.models.verification import VerificationCase
        from server.models.subscription import SearchCharge, Subscription, SubscriptionPlan
    except ModuleNotFoundError:
        from models.user import User
        from models.audit_log import AuditLog
        from models.consumer import Consumer
        from models.verification import VerificationCase
        from models.subscription import SearchCharge, Subscription, SubscriptionPlan

    try:
        from server.controllers.consumer_controller import consumer_bp
    except ModuleNotFoundError:
        from controllers.consumer_controller import consumer_bp

    # Register application blueprints.
    app.register_blueprint(auth_bp)
    app.register_blueprint(consumer_bp)
    app.register_blueprint(gm_bp)

    with app.app_context():
        db.create_all()

        if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite"):
            db.session.execute(text("""
                CREATE TRIGGER IF NOT EXISTS audit_logs_no_update
                BEFORE UPDATE ON audit_logs
                BEGIN
                    SELECT RAISE(ABORT, 'audit logs are append-only');
                END
            """))

            db.session.execute(text("""
                CREATE TRIGGER IF NOT EXISTS audit_logs_no_delete
                BEFORE DELETE ON audit_logs
                BEGIN
                    SELECT RAISE(ABORT, 'audit logs are append-only');
                END
            """))

            db.session.commit()

    @app.errorhandler(401)
    def unauthorized_error(error):
        return jsonify({"error": "Unauthorized"}), 401

    @app.errorhandler(403)
    def forbidden_error(error):
        return jsonify({"error": "Forbidden"}), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"error": "Not found"}), 404

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
