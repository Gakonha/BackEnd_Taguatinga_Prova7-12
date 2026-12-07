# Desenvolvido por Antonio Medeiros
from flask import Blueprint, jsonify, request
from database import get_db
from routes.auth import token_required

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")


def livro_json(row):
    return {
        "id": row["id"], "titulo": row["titulo"], "ano": row["ano"],
        "autor_id": row["autor_id"],
        "autor": {"nome": row["autor_nome"], "nacionalidade": row["autor_nacionalidade"]}
        if "autor_nome" in row.keys() else None
    }


@livros_bp.get("")
def listar_livros():
    db = get_db()
    rows = db.execute("""
        SELECT l.*, a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
        FROM livros l LEFT JOIN autores a ON l.autor_id = a.id ORDER BY l.id
    """).fetchall()
    db.close()
    return jsonify([livro_json(row) for row in rows]), 200


@livros_bp.get("/<int:livro_id>")
def consultar_livro(livro_id):
    db = get_db()
    row = db.execute("""
        SELECT l.*, a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
        FROM livros l LEFT JOIN autores a ON l.autor_id = a.id WHERE l.id = ?
    """, (livro_id,)).fetchone()
    db.close()
    if row is None:
        return jsonify({"erro": "Livro não encontrado"}), 404
    return jsonify(livro_json(row)), 200


@livros_bp.post("")
@token_required("administrador")
def cadastrar_livro():
    dados = request.get_json(silent=True) or {}
    titulo = dados.get("titulo")
    autor_id = dados.get("autor_id")
    if not titulo or autor_id is None:
        return jsonify({"erro": "titulo e autor_id são obrigatórios"}), 400
    db = get_db()
    autor = db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if autor is None:
        db.close()
        return jsonify({"erro": "Autor informado não existe"}), 400
    cursor = db.execute("INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)", (titulo, dados.get("ano"), autor_id))
    db.commit()
    novo = db.execute("""
        SELECT l.*, a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
        FROM livros l LEFT JOIN autores a ON l.autor_id = a.id WHERE l.id = ?
    """, (cursor.lastrowid,)).fetchone()
    db.close()
    return jsonify(livro_json(novo)), 201


@livros_bp.put("/<int:livro_id>")
@token_required("administrador")
def atualizar_livro(livro_id):
    dados = request.get_json(silent=True) or {}
    titulo = dados.get("titulo")
    autor_id = dados.get("autor_id")
    if not titulo or autor_id is None:
        return jsonify({"erro": "titulo e autor_id são obrigatórios"}), 400
    db = get_db()
    existente = db.execute("SELECT * FROM livros WHERE id = ?", (livro_id,)).fetchone()
    if existente is None:
        db.close()
        return jsonify({"erro": "Livro não encontrado"}), 404
    autor = db.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if autor is None:
        db.close()
        return jsonify({"erro": "Autor informado não existe"}), 400
    db.execute("UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?", (titulo, dados.get("ano", existente["ano"]), autor_id, livro_id))
    db.commit()
    atualizado = db.execute("""
        SELECT l.*, a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
        FROM livros l LEFT JOIN autores a ON l.autor_id = a.id WHERE l.id = ?
    """, (livro_id,)).fetchone()
    db.close()
    return jsonify(livro_json(atualizado)), 200


@livros_bp.delete("/<int:livro_id>")
@token_required("administrador")
def excluir_livro(livro_id):
    db = get_db()
    existente = db.execute("SELECT * FROM livros WHERE id = ?", (livro_id,)).fetchone()
    if existente is None:
        db.close()
        return jsonify({"erro": "Livro não encontrado"}), 404
    db.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    db.commit()
    db.close()
    return jsonify({"mensagem": "Livro excluído"}), 200
