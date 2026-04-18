from flask import request, jsonify
from config.database import db
from models.models import Course, Category
from datetime import datetime


def get_courses():
    query = Course.query

    categoria_id = request.args.get("categoria")
    fecha_inicio = request.args.get("fecha_inicio")
    fecha_fin = request.args.get("fecha_fin")

    if categoria_id:
        query = query.filter(Course.categoria_id == categoria_id)

    if fecha_inicio:
        try:
            fecha_inicio_dt = datetime.strptime(fecha_inicio, "%Y-%m-%d")
            query = query.filter(Course.fecha_creacion >= fecha_inicio_dt)
        except ValueError:
            return jsonify({"error": "Formato de fecha_inicio inválido. Use YYYY-MM-DD"}), 400

    if fecha_fin:
        try:
            fecha_fin_dt = datetime.strptime(fecha_fin, "%Y-%m-%d")
            # Include the whole last day
            fecha_fin_dt = fecha_fin_dt.replace(hour=23, minute=59, second=59)
            query = query.filter(Course.fecha_creacion <= fecha_fin_dt)
        except ValueError:
            return jsonify({"error": "Formato de fecha_fin inválido. Use YYYY-MM-DD"}), 400

    courses = query.all()
    return jsonify({
        "data": [c.to_dict() for c in courses],
        "total": len(courses)
    }), 200


def get_course(course_id):
    course = Course.query.get(course_id)
    if not course:
        return jsonify({"error": "Curso no encontrado"}), 404
    return jsonify({"data": course.to_dict()}), 200


def create_course():
    data = request.get_json(force=True, silent=True)

    if not data:
        return jsonify({"error": "Se requiere un body en formato JSON"}), 400

    required = ["nombre", "descripcion", "categoria_id", "precio"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Campos requeridos faltantes: {', '.join(missing)}"}), 400

    if not Category.query.get(data["categoria_id"]):
        return jsonify({"error": "La categoría especificada no existe"}), 404

    try:
        precio = float(data["precio"])
        if precio < 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "El precio debe ser un número positivo"}), 400

    fecha_creacion = datetime.utcnow()
    if data.get("fecha_creacion"):
        try:
            fecha_creacion = datetime.strptime(data["fecha_creacion"], "%Y-%m-%d")
        except ValueError:
            return jsonify({"error": "Formato de fecha_creacion inválido. Use YYYY-MM-DD"}), 400

    course = Course(
        nombre=data["nombre"],
        descripcion=data["descripcion"],
        categoria_id=data["categoria_id"],
        precio=precio,
        fecha_creacion=fecha_creacion,
    )
    db.session.add(course)
    db.session.commit()

    return jsonify({
        "message": "Curso creado exitosamente",
        "data": course.to_dict()
    }), 201


def update_course(course_id):
    course = Course.query.get(course_id)
    if not course:
        return jsonify({"error": "Curso no encontrado"}), 404

    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"error": "No se proporcionaron datos para actualizar"}), 400

    if "nombre" in data:
        course.nombre = data["nombre"]
    if "descripcion" in data:
        course.descripcion = data["descripcion"]
    if "categoria_id" in data:
        if not Category.query.get(data["categoria_id"]):
            return jsonify({"error": "La categoría especificada no existe"}), 404
        course.categoria_id = data["categoria_id"]
    if "precio" in data:
        try:
            precio = float(data["precio"])
            if precio < 0:
                raise ValueError
            course.precio = precio
        except (ValueError, TypeError):
            return jsonify({"error": "El precio debe ser un número positivo"}), 400
    if "fecha_creacion" in data:
        try:
            course.fecha_creacion = datetime.strptime(data["fecha_creacion"], "%Y-%m-%d")
        except ValueError:
            return jsonify({"error": "Formato de fecha_creacion inválido. Use YYYY-MM-DD"}), 400

    db.session.commit()
    return jsonify({
        "message": "Curso actualizado exitosamente",
        "data": course.to_dict()
    }), 200


def delete_course(course_id):
    course = Course.query.get(course_id)
    if not course:
        return jsonify({"error": "Curso no encontrado"}), 404

    db.session.delete(course)
    db.session.commit()
    return jsonify({"message": "Curso eliminado exitosamente"}), 200
