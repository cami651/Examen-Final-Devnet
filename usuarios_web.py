# Item 3 - Sitio web con usuarios y contraseñas en hash (SQLite) - puerto 5800
import sqlite3          # base de datos SQL
import hashlib          # gestion de claves (hash)
import os
from flask import Flask, request

app = Flask(__name__)
db_name = "usuarios.db"

def crear_tabla():
    conn = sqlite3.connect(db_name)
    conn.execute("CREATE TABLE IF NOT EXISTS USER_HASH (USERNAME TEXT PRIMARY KEY NOT NULL, HASH TEXT NOT NULL)")
    conn.commit()
    conn.close()

def generar_hash(password):
    salt = os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000)
    return salt.hex() + ":" + h.hex()

def verificar_hash(password, guardado):
    salt_hex, hash_hex = guardado.split(":")
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100000)
    return h.hex() == hash_hex

@app.route("/")
def inicio():
    return "Examen DevNet - Camila Vidal - Usuarios con hash"

@app.route("/signup/v2", methods=["POST"])
def registrar():
    usuario = request.form["username"]
    clave = request.form["password"]
    conn = sqlite3.connect(db_name)
    try:
        conn.execute("INSERT INTO USER_HASH (USERNAME, HASH) VALUES (?, ?)", (usuario, generar_hash(clave)))
        conn.commit()
    except sqlite3.IntegrityError:
        return "El usuario ya existe\n"
    finally:
        conn.close()
    return "Usuario registrado correctamente\n"

@app.route("/login/v2", methods=["POST"])
def validar():
    usuario = request.form["username"]
    clave = request.form["password"]
    conn = sqlite3.connect(db_name)
    fila = conn.execute("SELECT HASH FROM USER_HASH WHERE USERNAME = ?", (usuario,)).fetchone()
    conn.close()
    if fila and verificar_hash(clave, fila[0]):
        return "Login exitoso: usuario validado\n"
    return "Usuario o contraseña inválidos\n"

if __name__ == "__main__":
    crear_tabla()
    app.run(host="0.0.0.0", port=5800)