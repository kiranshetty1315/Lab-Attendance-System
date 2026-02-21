from flask import Flask
from modules.kiosk.routes import kiosk_bp
from modules.admin.routes import admin_bp

def create_app():
    app = Flask(__name__)

    # 🔐 REQUIRED FOR ADMIN LOGIN
    app.secret_key = "dev-secret-key-change-later"
    app.config["SESSION_COOKIE_HTTPONLY"] = True

    app.register_blueprint(kiosk_bp, url_prefix="/kiosk")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
