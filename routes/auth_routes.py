from flask import Blueprint
from controllers.auth_controller import register, login, me
from controllers.cognito_controller import cognito_register, cognito_login, cognito_list_courses
from middlewares.jwt_middleware import jwt_required
from middlewares.cognito_middleware import cognito_required

auth_bp = Blueprint("auth", __name__)


# ─── JWT Auth ────────────────────────────────────────────────

@auth_bp.route("/auth/register", methods=["POST"])
def post_register():
    """
    Registrar nuevo usuario (JWT)
    ---
    tags:
      - Auth JWT
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [nombre, email, password]
          properties:
            nombre:
              type: string
              example: Juan Pérez
            email:
              type: string
              example: juan@example.com
            password:
              type: string
              example: "MiPassword123"
    responses:
      201:
        description: Usuario registrado y token generado
      400:
        description: Campos faltantes
      409:
        description: Email ya registrado
    """
    return register()


@auth_bp.route("/auth/login", methods=["POST"])
def post_login():
    """
    Login de usuario (JWT)
    ---
    tags:
      - Auth JWT
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [email, password]
          properties:
            email:
              type: string
              example: juan@example.com
            password:
              type: string
              example: "MiPassword123"
    responses:
      200:
        description: Login exitoso, retorna token JWT
      401:
        description: Credenciales inválidas
    """
    return post_login_handler()


def post_login_handler():
    return login()


@auth_bp.route("/auth/me", methods=["GET"])
@jwt_required
def get_me():
    """
    Obtener usuario autenticado (JWT)
    ---
    tags:
      - Auth JWT
    security:
      - Bearer: []
    responses:
      200:
        description: Datos del usuario autenticado
      401:
        description: Token inválido o expirado
    """
    return me()


# ─── Cognito Auth ─────────────────────────────────────────────

@auth_bp.route("/cognito/register", methods=["POST"])
def post_cognito_register():
    """
    Registrar usuario en AWS Cognito
    ---
    tags:
      - Auth Cognito
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [nombre, email, password]
          properties:
            nombre:
              type: string
              example: Juan Pérez
            email:
              type: string
              example: juan@example.com
            password:
              type: string
              example: "MiPassword123!"
    responses:
      201:
        description: Usuario registrado en Cognito
      400:
        description: Datos inválidos
      409:
        description: Usuario ya existe
    """
    return cognito_register()


@auth_bp.route("/cognito/login", methods=["POST"])
def post_cognito_login():
    """
    Login con AWS Cognito
    ---
    tags:
      - Auth Cognito
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [email, password]
          properties:
            email:
              type: string
              example: juan@example.com
            password:
              type: string
              example: "MiPassword123!"
    responses:
      200:
        description: Login exitoso, retorna tokens de Cognito
      401:
        description: Credenciales inválidas
    """
    return cognito_login()


@auth_bp.route("/cognito/courses", methods=["GET"])
@cognito_required
def get_cognito_courses():
    """
    Listar cursos (protegido con Cognito)
    ---
    tags:
      - Auth Cognito
    security:
      - Bearer: []
    responses:
      200:
        description: Lista de cursos para usuarios autenticados con Cognito
      401:
        description: Token de Cognito inválido o expirado
    """
    return cognito_list_courses()
