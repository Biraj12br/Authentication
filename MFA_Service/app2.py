from flask import Flask
from MFA_Service.mfa_routes.routes import mfa_bp, mfa_v2
from MFA_Service.utils.error_handler import register_error_handlers
from MFA_Service.models.db import db
from MFA_Service.models.db_tables import *


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"]= "mysql://root:Biraj351@localhost/authentication"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.register_blueprint(mfa_bp, url_prefix="/api/v1/mfa")
app.register_blueprint(mfa_v2, url_prefix="/api/v2/mfa")


db.init_app(app)
register_error_handlers(app)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        app.run(debug=True, port=5002)