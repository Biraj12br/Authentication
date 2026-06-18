from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import random
import bcrypt
from MFA_Service.utils.otp_manager import generate_otp, verify_otp
from MFA_Service.models.db_tables import TenantRequirements, OTPDetails
from MFA_Service.kafka.producer import send_otp_email, send_email_async
from MFA_Service.models.db import db
from MFA_Service.utils.logger import logger


mfa_bp = Blueprint("mfa", __name__)

@mfa_bp.route("/create-otp", methods=["POST"])
def create_otp():
    email = request.json["email"]

    otp = generate_otp(email)

    # async call via Kafka
    send_otp_email(email, otp)

    return jsonify({"msg": "OTP generated"})


@mfa_bp.route("/verify-otp", methods=["POST"])
def verify():
    data = request.json
    email = data.get('email')
    otp = data.get("otp")
    if verify_otp(email, otp):
        return jsonify({"msg": "OTP valid"})
    return jsonify({"msg": "Invalid OTP"}), 400


#---------------------- VERSION 2 --------------------------


mfa_v2 = Blueprint("mfa_v2", __name__)

COOLDOWN_SECONDS = 15
MAX_RETRY = 3


@mfa_v2.route("/tenant/config", methods=["POST"])
def config():
    try:
        data = request.json

        configuration = db.session.query(TenantRequirements).filter_by(tenant_name="abc").first()

        configuration.otp_length = data.get("otp_length", configuration.otp_length)
        configuration.otp_expiry_time_in_seconds = data.get("otp_expiry_time_in_seconds", configuration.otp_expiry_time_in_seconds)
        configuration.message_template = data.get("message_template", configuration.message_template)

        db.session.commit()

        return jsonify(message = "Configuration done")

    except Exception as e:
        print(f"Error: {str(e)}")
        return {"msg": str(e)}



@mfa_v2.route("/tenant/create-otp", methods=["POST"])
def create_otp_v2():
    try:
        data = request.json
        email = data.get("email")

        tenant_data = TenantRequirements.query.filter_by(
            tenant_name="abc"
        ).first()

        if not tenant_data:
            return {"msg": "Invalid tenant"}, 404

        # Check resend cooldown
        last_otp = OTPDetails.query.filter_by(email=email)\
            .order_by(OTPDetails.sl_no.desc()).first()

        if last_otp and last_otp.last_retry_time:
            if (datetime.now() - last_otp.last_retry_time).seconds < COOLDOWN_SECONDS:
                return {"msg": "Cooldown active"}, 429

        otp = ''.join([str(random.randint(0, 9)) for _ in range(tenant_data.otp_length)])

        hashed = bcrypt.hashpw(otp.encode(), bcrypt.gensalt()).decode()

        issue = datetime.now()
        expiry = issue + timedelta(seconds=tenant_data.otp_expiry_time_in_seconds)

        new_otp = OTPDetails(
            email=email,
            otp_hash=hashed,
            issue_at=issue,
            expiry_time=expiry,
            last_retry_time=issue
        )

        db.session.add(new_otp)
        db.session.commit()

        # format template
        otp = tenant_data.message_template.replace("{otp}", otp)

        send_email_async(email, otp)

        logger.info(f"OTP created for {email}")

        return {"msg": "OTP sent (v2)"}


    except Exception as e:
        print("ERROR:", str(e))
        return {"error": str(e)}, 500



@mfa_v2.route("/tenant/verify-otp", methods=["POST"])
def verify_v2():
    try:
        data = request.json
        email = data.get("email")
        otp = data.get("otp")

        record = OTPDetails.query.filter_by(email=email)\
            .order_by(OTPDetails.sl_no.desc()).first()

        if not record:
            return {"msg": "No OTP"}, 404

        if record.status == "USED":
            record.retry_count += 1
            db.session.commit()
            return {"msg": "Already used"}, 400

        if datetime.now() > record.expiry_time:
            record.retry_count += 1
            db.session.commit()
            return {"msg": "Expired"}, 400

        if record.retry_count >= MAX_RETRY:
            return {"msg": "Max retries exceeded"}, 429

        if bcrypt.checkpw(otp.encode(), record.otp_hash.encode()):
            record.status = "USED"
            record.retry_count += 1
            db.session.commit()
            return {"msg": "Valid OTP"}, 200

        record.retry_count += 1
        db.session.commit()

        return {"msg": "Invalid OTP"}, 400

    except Exception as e:
        print("ERROR:", str(e))
        return {"error": str(e)}, 500