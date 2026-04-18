import bcrypt
from flask import request, jsonify
from config.database import db
from models.models import User
from middlewares.jwt_middleware import generate_token


def register():
    data = request.get_json(force=True, silent=True)

    if not data:
        return jsonify({"error": "Se requiere un body en formato JSON"}), 400

    required = ["nombre", "email", "password"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Campos requeridos faltantes: {', '.join(missing)}"}), 400

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Ya existe un usuario con ese email"}), 409

    password_hash = bcrypt.hashpw(
        data["password"].encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    user = User(
        nombre=data["nombre"],
        email=data["email"],
        password_hash=password_hash,
    )
    db.session.add(user)
    db.session.commit()

    token = generate_token(user.id, user.email)

    return jsonify({
        "message": "Usuario registrado exitosamente",
        "token": token,
        "user": user.to_dict(),
    }), 201


def login():
    data = request.get_json(force=True, silent=True)

    if not data:
        return jsonify({"error": "Se requiere un body en formato JSON"}), 400

    if not data.get("email") or not data.get("password"):
        return jsonify({"error": "Email y password son requeridos"}), 400

    user = User.query.filter_by(email=data["email"]).first()

    if not user or not bcrypt.checkpw(
        data["password"].encode("utf-8"), user.password_hash.encode("utf-8")
    ):
        return jsonify({"error": "Credenciales inválidas"}), 401

    token = generate_token(user.id, user.email)

    return jsonify({
        "message": "Login exitoso",
        "token": token,
        "user": user.to_dict(),
    }), 200


def me():
    user_id = request.current_user.get("user_id")
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404
    return jsonify({"data": user.to_dict()}), 200
