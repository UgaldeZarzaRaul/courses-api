import os
import json
import boto3
import jwt
import requests
from functools import wraps
from flask import request, jsonify

REGION = os.getenv("COGNITO_REGION", "us-east-1")
USER_POOL_ID = os.getenv("COGNITO_USER_POOL_ID", "")
CLIENT_ID = os.getenv("COGNITO_CLIENT_ID", "")

_jwks_cache = None

def get_cognito_jwks():
    global _jwks_cache
    if _jwks_cache:
        return _jwks_cache
    url = f"https://cognito-idp.{REGION}.amazonaws.com/{USER_POOL_ID}/.well-known/jwks.json"
    resp = requests.get(url, timeout=5)
    _jwks_cache = resp.json()
    return _jwks_cache


def cognito_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization")

        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if not token:
            return jsonify({"error": "Token de Cognito requerido"}), 401

        try:
            jwks = get_cognito_jwks()
            header = jwt.get_unverified_header(token)
            key = next((k for k in jwks["keys"] if k["kid"] == header["kid"]), None)

            if not key:
                return jsonify({"error": "Clave pública no encontrada"}), 401

            public_key = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(key))
            payload = jwt.decode(
                token,
                public_key,
                algorithms=["RS256"],
                audience=CLIENT_ID,
            )
            request.current_user = payload

        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token de Cognito expirado"}), 401
        except Exception as e:
            return jsonify({"error": f"Token de Cognito inválido: {str(e)}"}), 401

        return f(*args, **kwargs)
    return decorated
