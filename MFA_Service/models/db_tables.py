
from MFA_Service.models.db import db

class TenantRequirements(db.Model):
    __tablename__ = "tenant_requirements"

    sl_no = db.Column(db.Integer, primary_key=True)
    tenant_name = db.Column(db.String(100), unique=True)
    otp_length = db.Column(db.Integer)
    otp_expiry_time_in_seconds = db.Column(db.Integer)
    message_template = db.Column(db.Text)


class OTPDetails(db.Model):
    __tablename__ = "otp_details"

    sl_no = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255))
    otp_hash = db.Column(db.String(500))
    issue_at = db.Column(db.DateTime)
    expiry_time = db.Column(db.DateTime)
    status = db.Column(db.String(20), default="NOT_USED")
    retry_count = db.Column(db.Integer, default=0)
    last_retry_time = db.Column(db.DateTime)