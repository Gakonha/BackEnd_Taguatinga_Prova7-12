# Desenvolvido por Antonio Medeiros
import os

from flask import Flask, jsonify

from database import init_db
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        JWT_SECRET=os.getenv("JWT_SECRET", "chave-jwt-biblioteca-2026"),
        JSON_SORT_KEYS=False,
    )

    if test_config:
        app.config.update(test_config)

    init_db()

    app.register_blueprint(auth_bp)
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)

    @app.errorhandler(404)
    def rota_nao_encontrada(_erro):
        return jsonify({"erro": "Rota não encontrada"}), 404

    @app.errorhandler(405)
    def metodo_nao_permitido(_erro):
        return jsonify({"erro": "Método HTTP não permitido"}), 405

    @app.errorhandler(500)
    def erro_interno(_erro):
        return jsonify({"erro": "Erro interno do servidor"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

