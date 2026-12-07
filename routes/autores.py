# Desenvolvido por Antonio Medeiros
from flask import Blueprint, jsonify, request
from database import get_db
from routes.auth import token_required

autores_bp = Blueprint("autores", __name__, url_prefix="/autores")


def autor_json(row):
    return {"id": row["id"], "nome": row["nome"], "nacionalidade": row["nacionalidade"]}


@autores_bp.get("")
def listar_autores():
    db = get_db()
    rows = db.execute("SELECT * FROM autores ORDER BY id").fetchall()
    db.close()
    return jsonify([autor_json(row) for row in rows]), 200


@autores_bp.get("/<int:autor_id>")
def consultar_autor(autor_id):
    db = get_db()
    row = db.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    db.close()
    if row is None:
        return jsonify({"erro": "Autor não encontrado"}), 404
    return jsonify(autor_json(row)), 200


@autores_bp.post("")
@token_required("administrador")
def cadastrar_autor():
    dados = request.get_json(silent=True) or {}
    nome = dados.get("nome")
    if not nome:
        return jsonify({"erro": "O campo nome é obrigatório"}), 400
    db = get_db()
    cursor = db.execute("INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)", (nome, dados.get("nacionalidade")))
    db.commit()
    novo = db.execute("SELECT * FROM autores WHERE id = ?", (cursor.lastrowid,)).fetchone()
    db.close()
    return jsonify(autor_json(novo)), 201


@autores_bp.put("/<int:autor_id>")
@token_required("administrador")
def atualizar_autor(autor_id):
    dados = request.get_json(silent=True) or {}
    nome = dados.get("nome")
    if not nome:
        return jsonify({"erro": "O campo nome é obrigatório"}), 400
    db = get_db()
    existente = db.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if existente is None:
        db.close()
        return jsonify({"erro": "Autor não encontrado"}), 404
    db.execute("UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?", (nome, dados.get("nacionalidade", existente["nacionalidade"]), autor_id))
    db.commit()
    atualizado = db.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    db.close()
    return jsonify(autor_json(atualizado)), 200


@autores_bp.delete("/<int:autor_id>")
@token_required("administrador")
def excluir_autor(autor_id):
    db = get_db()
    existente = db.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if existente is None:
        db.close()
        return jsonify({"erro": "Autor não encontrado"}), 404
    try:
        db.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        db.commit()
    except Exception:
        db.close()
        return jsonify({"erro": "Não é possível excluir autor com livros cadastrados"}), 409
    db.close()
    return jsonify({"mensagem": "Autor excluído"}), 200
