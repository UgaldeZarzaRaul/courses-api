from flask import request, jsonify
from config.database import db
from models.models import Category


def create_category():
    data = request.get_json(force=True, silent=True)

    if not data or not data.get("nombre"):
        return jsonify({"error": "El campo 'nombre' es requerido"}), 400

    if Category.query.filter_by(nombre=data["nombre"]).first():
        return jsonify({"error": "Ya existe una categoría con ese nombre"}), 409

    category = Category(nombre=data["nombre"])
    db.session.add(category)
    db.session.commit()

    return jsonify({
        "message": "Categoría creada exitosamente",
        "data": category.to_dict()
    }), 201


def get_categories():
    categories = Category.query.all()
    return jsonify({
        "data": [c.to_dict() for c in categories],
        "total": len(categories)
    }), 200
