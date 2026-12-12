from dotenv import load_dotenv
from flask import Flask, jsonify

load_dotenv()

try:
    from server.config import Config
    from server.controllers.auth_controller import auth_bp
    from server.models import db
except ModuleNotFoundError:
    from config import Config
    from controllers.auth_controller import auth_bp
    from models import db


def create_app(config_class=Config, test_config=None):
    app = Flask(__name__)
    app.config.from_object(config_class)

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.register_blueprint(auth_bp)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
