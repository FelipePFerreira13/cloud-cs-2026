from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os

app = FastAPI(title="API de Usuários", version="1.0.0")

DB_PATH = "/data/database.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs("/data", exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript(open("/app/init.sql").read())
    conn.commit()
    conn.close()


@app.on_event("startup")
def startup_event():
    init_db()

class Usuario(BaseModel):
    nome: str
    email: str


class UsuarioResponse(BaseModel):
    id: int
    nome: str
    email: str


@app.get("/", summary="Health check")
def root():
    return {"status": "ok", "mensagem": "API de Usuários rodando!"}


@app.get("/usuarios", response_model=list[UsuarioResponse], summary="Lista todos os usuários")
def listar_usuarios():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, email FROM usuarios")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/usuarios/{usuario_id}", response_model=UsuarioResponse, summary="Busca um usuário por ID")
def buscar_usuario(usuario_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, email FROM usuarios WHERE id = ?", (usuario_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return dict(row)

@app.post("/usuarios", response_model=UsuarioResponse)
def criar_usuario(usuario: Usuario):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO usuarios (nome, email) VALUES (?, ?)",
            (usuario.nome, usuario.email)
        )
        conn.commit()
        user_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Email já existe")

    conn.close()
    return {"id": user_id, **usuario.dict()}


@app.put("/usuarios/{usuario_id}", response_model=UsuarioResponse)
def atualizar_usuario(usuario_id: int, usuario: Usuario):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE usuarios SET nome = ?, email = ? WHERE id = ?",
        (usuario.nome, usuario.email, usuario_id)
    )

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    conn.commit()
    conn.close()

    return {"id": usuario_id, **usuario.dict()}

@app.delete("/usuarios/{usuario_id}")
def deletar_usuario(usuario_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    conn.commit()
    conn.close()

    return {"mensagem": "Usuário deletado com sucesso"}