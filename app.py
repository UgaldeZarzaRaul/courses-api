import pymysql
pymysql.install_as_MySQLdb()

from dotenv import load_dotenv
load_dotenv()  # <-- carga el .env ANTES de todo

from flask import Flask, jsonify
from flasgger import Swagger
from config.database import db, Config
from routes.course_routes import course_bp
from routes.category_routes import category_bp
from routes.auth_routes import auth_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    swagger_config = {
        "headers": [],
        "specs": [{"endpoint": "apispec", "route": "/apispec.json", "rule_filter": lambda rule: True, "model_filter": lambda tag: True}],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/docs",
    }

    swagger_template = {
        "swagger": "2.0",
        "info": {
            "title": "Courses API v2",
            "description": "API REST con JWT, AWS Cognito, MySQL",
            "version": "2.0.0",
        },
        "basePath": "/",
        "schemes": ["http", "https"],
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "Ingresa: Bearer {token}",
            }
        },
        "definitions": {
            "Course": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "nombre": {"type": "string"},
                    "descripcion": {"type": "string"},
                    "categoria_id": {"type": "integer"},
                    "categoria": {"type": "string"},
                    "precio": {"type": "number"},
                    "fecha_creacion": {"type": "string"},
                },
            }
        },
    }

    Swagger(app, config=swagger_config, template=swagger_template)

    db.init_app(app)
    with app.app_context():
        db.create_all()

    app.register_blueprint(course_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(auth_bp)

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Recurso no encontrado"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Método no permitido"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Error interno del servidor"}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)