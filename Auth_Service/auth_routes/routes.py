from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
import requests
from Auth_Service.utils.logger import logger

auth_bp = Blueprint("auth", __name__)

credentials = {"email":"birajbhusan12@gmail.com", "password":12345}

email = credentials.get("email")
password = credentials.get("password")

MFA_URL_CREATE_OTP = "http://localhost:5002/api/v1/mfa/create-otp"
MFA_URL_VERIFY_OTP = "http://localhost:5002/api/v1/mfa/verify-otp"

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    email1 = data.get("email")
    password1 = data.get("password")

    # Dummy validation
    if email1 != email or password1 != password:
        return jsonify({"msg": "Invalid credentials"}), 401

    # Call MFA service (sync)
    requests.post(MFA_URL_CREATE_OTP, json={"email": email1})

    return jsonify({"msg": "OTP sent"}), 200


@auth_bp.route("/verify", methods=["POST"])
def verify():
    data = request.json
    email = data.get("email")
    otp = data.get("otp")

    info = {"email":email, "otp":otp}

    response = requests.post( MFA_URL_VERIFY_OTP, json = info)

    if response.status_code != 200:
        return jsonify({"msg": "OTP failed"}), 401

    token = create_access_token(identity=email)

    return jsonify({"message":"OTP Valid","access_token": token})


#------------------------ VERSION 2 --------------------------------

auth_v2 = Blueprint("auth_v2", __name__)

MFA_URL_CONFIG_V2 = "http://localhost:5002/api/v2/mfa/tenant/config"
MFA_URL_CREATE_OTP_V2 = "http://localhost:5002/api/v2/mfa/tenant/create-otp"
MFA_URL_VERIFY_OTP_V2 = "http://localhost:5002/api/v2/mfa/tenant/verify-otp"



@auth_v2.route("/<tenant>/admin_config", methods=['POST'])
def admin(tenant):
    data = request.json
    email = data.get("email")
    password = data.get("password")
    otp_length = data.get("otp_length")
    otp_expiry_time_in_seconds = data.get("otp_expiry_time_in_seconds")
    message_template = data.get("message_template")

    logger.info(f"Login request for tenant {tenant}")

    if email != email or password != password:
        return jsonify({"msg": "Invalid credentials"}), 401

    config = {"otp_length":otp_length,
              "otp_expiry_time_in_seconds":otp_expiry_time_in_seconds,
              "message_template": message_template}

    response = requests.post(
        MFA_URL_CONFIG_V2,
        json=config
    )

    if response.status_code != 200:
        return {"msg": "Configuration not changed"}, 401

    return {"msg": "Configuration changed"}




@auth_v2.route("/<tenant>/login", methods=["POST"])
def login_v2(tenant):
    data = request.json
    email1 = data.get('email')
    password1 = data.get("password")

    logger.info(f"Login request for tenant {tenant}")

    if email1 != email or password1 != password:
        return jsonify({"msg": "Invalid credentials"}), 401

    requests.post(
        MFA_URL_CREATE_OTP_V2,
        json={"email": email1}
    )

    return {"msg": "OTP sent (v2)"}



@auth_v2.route("/<tenant>/verify", methods=["POST"])
def verify_v2(tenant):
    data = request.json
    email = data.get("email")
    otp = data.get("otp")

    info = {"email": email, "otp": otp}

    response = requests.post(MFA_URL_VERIFY_OTP_V2,
        json=info
    )

    if response.status_code != 200:
        return {"msg": "OTP failed"}, 401

    token = create_access_token(identity=email)
    return {"message":"OTP is Valid",
            "token": token}

