from flask import Blueprint
from controllers.category_controller import create_category, get_categories

category_bp = Blueprint("categories", __name__, url_prefix="/categories")


@category_bp.route("", methods=["POST"])
def post_category():
    """
    Crear una nueva categoría
    ---
    tags:
      - Categorías
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - nombre
          properties:
            nombre:
              type: string
              example: Programación
    responses:
      201:
        description: Categoría creada exitosamente
        schema:
          type: object
          properties:
            message:
              type: string
            data:
              type: object
              properties:
                id:
                  type: integer
                nombre:
                  type: string
      400:
        description: Datos inválidos
      409:
        description: Categoría ya existe
    """
    return create_category()


@category_bp.route("", methods=["GET"])
def list_categories():
    """
    Listar todas las categorías
    ---
    tags:
      - Categorías
    responses:
      200:
        description: Lista de categorías
        schema:
          type: object
          properties:
            data:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  nombre:
                    type: string
            total:
              type: integer
    """
    return get_categories()
