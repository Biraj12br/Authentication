from flask import Flask
from flask_jwt_extended import JWTManager
from auth_routes.routes import auth_bp, auth_v2
from Auth_Service.utils.error_handler import register_error_handlers
from MFA_Service.models.db import db
from config import JWT_SECRET
import mysql.connector

app = Flask(__name__)
app.config['SECRET_KEY'] = "super_secret_key"
app.config["JWT_SECRET_KEY"] = JWT_SECRET

jwt = JWTManager(app)

from auth_routes.routes import auth_bp, auth_v2
app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
app.register_blueprint(auth_v2, url_prefix="/api/v2/auth")

register_error_handlers(app)

if __name__ == "__main__":
    app.run(debug=True, port=5001)

    #docker compose up -d
