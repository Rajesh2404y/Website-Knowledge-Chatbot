from flask import Flask

from app.config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    config_class.init_app(app)

    from app.routes.chat_routes import chat_bp
    from app.routes.scrape_routes import scrape_bp
    from app.routes.upload_routes import upload_bp

    app.register_blueprint(scrape_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(upload_bp)

    return app
