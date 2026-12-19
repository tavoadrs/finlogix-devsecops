import os

import datetime

from functools import wraps

from flask import Flask, request, jsonify

import jwt



app = Flask(__name__)



# Secretos inyectados en tiempo de ejecución desde AWS SSM Parameter Store / entorno

# (NUNCA quemados en el código fuente ni en el Dockerfile)

JWT_SECRET = os.environ.get("JWT_SECRET", "")

ADMIN_USER = os.environ.get("ADMIN_USER", "")

ADMIN_PASS = os.environ.get("ADMIN_PASS", "")



# Datos simulados de liquidaciones y trazabilidad de carga

LIQUIDACIONES = [

    {"id": "LIQ-1001", "transportista": "Transportes Sur SpA", "guia": "GD-88412", "monto_clp": 1250000, "estado": "Autorizada"},

    {"id": "LIQ-1002", "transportista": "Logística Araucanía Ltda.", "guia": "GD-88415", "monto_clp": 890000, "estado": "Pendiente"},

    {"id": "LIQ-1003", "transportista": "Cargas Biobío S.A.", "guia": "GD-88420", "monto_clp": 2100000, "estado": "Pagada"},

]



def require_auth(f):

    @wraps(f)

    def decorated(*args, **kwargs):

        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):

            return jsonify({"error": "Token requerido"}), 401

        token = auth_header.split(" ", 1)[1].strip()

        try:

            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])

            request.user = payload.get("sub")

        except Exception:

            return jsonify({"error": "Token inválido o expirado"}), 401

        return f(*args, **kwargs)

    return decorated



@app.route("/health", methods=["GET"])

def health():

    return jsonify({"status": "ok", "service": "LogixPay-API"}), 200



@app.route("/api/v1/health", methods=["GET"])

def api_health():

    return jsonify({"status": "ok", "service": "LogixPay-API"}), 200



@app.route("/api/v1/auth/login", methods=["POST"])

def login():

    if not JWT_SECRET or not ADMIN_USER or not ADMIN_PASS:

        return jsonify({"error": "Servicio sin configuración de credenciales en entorno"}), 500



    data = request.get_json(silent=True) or {}

    username = data.get("username", "")

    password = data.get("password", "")



    if username == ADMIN_USER and password == ADMIN_PASS:

        exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)

        token = jwt.encode({"sub": username, "exp": exp}, JWT_SECRET, algorithm="HS256")

        return jsonify({"access_token": token, "token_type": "Bearer"}), 200



    return jsonify({"error": "Credenciales inválidas"}), 401



@app.route("/api/v1/liquidaciones", methods=["GET"])

@require_auth

def get_liquidaciones():

    return jsonify({

        "usuario": request.user,

        "total": len(LIQUIDACIONES),

        "data": LIQUIDACIONES

    }), 200



if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000)

