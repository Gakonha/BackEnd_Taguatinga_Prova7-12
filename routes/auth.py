# Desenvolvido por Antonio Medeiros
from functools import wraps
from datetime import datetime, timedelta, timezone
import jwt
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db

auth_bp = Blueprint("auth", __name__)


def token_required(perfil=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            if not header.startswith("Bearer "):
                return jsonify({"erro": "Token JWT ausente"}), 401
            token = header.split(" ", 1)[1]
            try:
                payload = jwt.decode(token, current_app.config["JWT_SECRET"], algorithms=["HS256"])
            except jwt.ExpiredSignatureError:
                return jsonify({"erro": "Token expirado"}), 401
            except jwt.InvalidTokenError:
                return jsonify({"erro": "Token inválido"}), 401
            if perfil and payload.get("perfil") != perfil:
                return jsonify({"erro": "Acesso permitido somente ao perfil administrador"}), 403
            request.usuario = payload
            return f(*args, **kwargs)
        return wrapper
    return decorator


@auth_bp.post("/cadastro")
def cadastro():
    dados = request.get_json(silent=True) or {}
    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "usuario")
    if not nome or not email or not senha:
        return jsonify({"erro": "nome, email e senha são obrigatórios"}), 400
    if perfil not in ("usuario", "administrador"):
        return jsonify({"erro": "perfil deve ser usuario ou administrador"}), 400

    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, generate_password_hash(senha), perfil)
        )
        db.commit()
        usuario_id = cursor.lastrowid
    except Exception:
        db.close()
        return jsonify({"erro": "Email já cadastrado"}), 409
    db.close()
    return jsonify({"mensagem": "Usuário cadastrado", "usuario": {"id": usuario_id, "nome": nome, "email": email, "perfil": perfil}}), 201


@auth_bp.post("/login")
def login():
    dados = request.get_json(silent=True) or {}
    email = dados.get("email")
    senha = dados.get("senha")
    if not email or not senha:
        return jsonify({"erro": "email e senha são obrigatórios"}), 400

    db = get_db()
    usuario = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    db.close()
    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Credenciais inválidas"}), 401

    payload = {
        "sub": str(usuario["id"]),
        "nome": usuario["nome"],
        "email": usuario["email"],
        "perfil": usuario["perfil"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=12)
    }
    token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")
    return jsonify({"token": token, "perfil": usuario["perfil"]}), 200


@auth_bp.get("/perfil")
@token_required()
def perfil():
    return jsonify({"usuario": {key: request.usuario[key] for key in ("sub", "nome", "email", "perfil")}}), 200
