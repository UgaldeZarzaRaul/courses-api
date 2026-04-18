import os
import hmac
import hashlib
import base64
import boto3
from flask import request, jsonify
from botocore.exceptions import ClientError


REGION = os.getenv("COGNITO_REGION", "us-east-1")
USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID", "")
CLIENT_ID = os.getenv("COGNITO_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("COGNITO_CLIENT_SECRET", "")


def get_secret_hash(username):
    message = username + CLIENT_ID
    dig = hmac.new(
        CLIENT_SECRET.encode("utf-8"),
        msg=message.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).digest()
    return base64.b64encode(dig).decode()


def cognito_register():
    data = request.get_json(force=True, silent=True)

    if not data:
        return jsonify({"error": "Se requiere un body en formato JSON"}), 400

    required = ["email", "password", "nombre"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Campos requeridos faltantes: {', '.join(missing)}"}), 400

    client = boto3.client("cognito-idp", region_name=REGION)

    try:
        kwargs = {
            "ClientId": CLIENT_ID,
            "Username": data["email"],
            "Password": data["password"],
            "UserAttributes": [
                {"Name": "email", "Value": data["email"]},
                {"Name": "name", "Value": data["nombre"]},
            ],
        }
        if CLIENT_SECRET:
            kwargs["SecretHash"] = get_secret_hash(data["email"])

        client.sign_up(**kwargs)

        return jsonify({
            "message": "Usuario registrado en Cognito. Verifica tu email para confirmar la cuenta.",
            "email": data["email"],
        }), 201

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_map = {
            "UsernameExistsException": ("El usuario ya existe", 409),
            "InvalidPasswordException": ("La contraseña no cumple los requisitos mínimos: 8 caracteres, mayúscula, número y símbolo", 400),
            "InvalidParameterException": ("Parámetros inválidos", 400),
        }
        msg, status = error_map.get(error_code, (str(e), 500))
        return jsonify({"error": msg}), status


def cognito_login():
    data = request.get_json(force=True, silent=True)

    if not data:
        return jsonify({"error": "Se requiere un body en formato JSON"}), 400

    if not data.get("email") or not data.get("password"):
        return jsonify({"error": "Email y password son requeridos"}), 400

    client = boto3.client("cognito-idp", region_name=REGION)

    try:
        kwargs = {
            "AuthFlow": "USER_PASSWORD_AUTH",
            "AuthParameters": {
                "USERNAME": data["email"],
                "PASSWORD": data["password"],
            },
            "ClientId": CLIENT_ID,
        }
        if CLIENT_SECRET:
            kwargs["AuthParameters"]["SECRET_HASH"] = get_secret_hash(data["email"])

        response = client.initiate_auth(**kwargs)

        # Manejar challenges de Cognito (ej: NEW_PASSWORD_REQUIRED)
        if response.get("ChallengeName"):
            return jsonify({
                "error": f"Cognito requiere acción adicional: {response['ChallengeName']}",
                "challenge": response["ChallengeName"],
                "session": response.get("Session", "")
            }), 400

        auth = response.get("AuthenticationResult")
        if not auth:
            return jsonify({"error": "No se pudo obtener el token de Cognito"}), 500

        return jsonify({
            "message": "Login exitoso con Cognito",
            "access_token": auth["AccessToken"],
            "id_token": auth["IdToken"],
            "refresh_token": auth["RefreshToken"],
            "token_type": auth["TokenType"],
        }), 200

    except ClientError as e:
        error_code = e.response["Error"]["Code"]
        error_map = {
            "NotAuthorizedException": ("Credenciales inválidas", 401),
            "UserNotFoundException": ("Usuario no encontrado", 404),
            "UserNotConfirmedException": ("Usuario no confirmado. Verifica tu email", 403),
        }
        msg, status = error_map.get(error_code, (str(e), 500))
        return jsonify({"error": msg}), status


def cognito_list_courses():
    from models.models import Course
    courses = Course.query.all()
    return jsonify({
        "message": "Cursos obtenidos con autenticación Cognito",
        "data": [c.to_dict() for c in courses],
        "total": len(courses),
    }), 200