from flask import Blueprint
from controllers.course_controller import (
    get_courses, get_course, create_course, update_course, delete_course
)
from middlewares.jwt_middleware import jwt_required

course_bp = Blueprint("courses", __name__, url_prefix="/courses")


@course_bp.route("", methods=["GET"])
def list_courses():
    """
    Listar y filtrar cursos (público)
    ---
    tags:
      - Cursos
    parameters:
      - in: query
        name: categoria
        type: integer
        required: false
      - in: query
        name: fecha_inicio
        type: string
        format: date
        example: "2026-03-01"
        required: false
      - in: query
        name: fecha_fin
        type: string
        format: date
        example: "2026-03-30"
        required: false
    responses:
      200:
        description: Lista de cursos
    """
    return get_courses()


@course_bp.route("/<int:course_id>", methods=["GET"])
def retrieve_course(course_id):
    """
    Obtener un curso por ID (público)
    ---
    tags:
      - Cursos
    parameters:
      - in: path
        name: course_id
        type: integer
        required: true
    responses:
      200:
        description: Curso encontrado
      404:
        description: Curso no encontrado
    """
    return get_course(course_id)


@course_bp.route("", methods=["POST"])
@jwt_required
def post_course():
    """
    Crear un nuevo curso (requiere JWT)
    ---
    tags:
      - Cursos
    security:
      - Bearer: []
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [nombre, descripcion, categoria_id, precio]
          properties:
            nombre:
              type: string
              example: Python desde cero
            descripcion:
              type: string
              example: Curso para principiantes
            categoria_id:
              type: integer
              example: 1
            precio:
              type: number
              example: 299.99
            fecha_creacion:
              type: string
              format: date
              example: "2026-03-20"
    responses:
      201:
        description: Curso creado
      401:
        description: No autorizado
    """
    return create_course()


@course_bp.route("/<int:course_id>", methods=["PUT"])
@jwt_required
def put_course(course_id):
    """
    Actualizar curso (requiere JWT)
    ---
    tags:
      - Cursos
    security:
      - Bearer: []
    consumes:
      - application/json
    parameters:
      - in: path
        name: course_id
        type: integer
        required: true
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            nombre:
              type: string
            descripcion:
              type: string
            categoria_id:
              type: integer
            precio:
              type: number
            fecha_creacion:
              type: string
              format: date
    responses:
      200:
        description: Curso actualizado
      401:
        description: No autorizado
      404:
        description: Curso no encontrado
    """
    return update_course(course_id)


@course_bp.route("/<int:course_id>", methods=["DELETE"])
@jwt_required
def remove_course(course_id):
    """
    Eliminar curso (requiere JWT)
    ---
    tags:
      - Cursos
    security:
      - Bearer: []
    parameters:
      - in: path
        name: course_id
        type: integer
        required: true
    responses:
      200:
        description: Curso eliminado
      401:
        description: No autorizado
      404:
        description: Curso no encontrado
    """
    return delete_course(course_id)
