from flask import Flask, request, jsonify, g
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

app.teardown_appcontext(close_db)

def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            password TEXT NOT NULL,
            address TEXT,
            created_at TEXT NOT NULL,
            modified_at TEXT NOT NULL
        )
        """
    )
    db.commit()

def now_iso():
    return datetime.utcnow().isoformat() + "Z"

@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name")
    password = data.get("password")
    address = data.get("address")
    if not name or not password:
        return jsonify({"error": "name and password are required"}), 400
    ts = now_iso()
    db = get_db()
    cur = db.execute(
        "INSERT INTO user (name, password, address, created_at, modified_at) VALUES (?, ?, ?, ?, ?)",
        (name, password, address, ts, ts),
    )
    db.commit()
    user_id = cur.lastrowid
    return jsonify({"id": user_id, "name": name, "address": address, "created_at": ts, "modified_at": ts}), 201

@app.route("/users", methods=["GET"])
def list_users():
    db = get_db()
    rows = db.execute("SELECT id, name, address, created_at, modified_at FROM user").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    db = get_db()
    row = db.execute("SELECT id, name, address, created_at, modified_at FROM user WHERE id = ?", (user_id,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))

@app.route("/users/<int:user_id>", methods=["PUT", "PATCH"])
def update_user(user_id):
    data = request.get_json(force=True, silent=True) or {}
    name = data.get("name")
    password = data.get("password")
    address = data.get("address")
    if name is None and password is None and address is None:
        return jsonify({"error": "no fields to update"}), 400
    db = get_db()
    row = db.execute("SELECT id FROM user WHERE id = ?", (user_id,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    fields = []
    values = []
    if name is not None:
        fields.append("name = ?")
        values.append(name)
    if password is not None:
        fields.append("password = ?")
        values.append(password)
    if address is not None:
        fields.append("address = ?")
        values.append(address)
    fields.append("modified_at = ?")
    values.append(now_iso())
    values.append(user_id)
    db.execute(f"UPDATE user SET {', '.join(fields)} WHERE id = ?", values)
    db.commit()
    updated = db.execute("SELECT id, name, address, created_at, modified_at FROM user WHERE id = ?", (user_id,)).fetchone()
    return jsonify(dict(updated))

@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    db = get_db()
    row = db.execute("SELECT id FROM user WHERE id = ?", (user_id,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    db.execute("DELETE FROM user WHERE id = ?", (user_id,))
    db.commit()
    return jsonify({"status": "deleted"})

if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(host="0.0.0.0", port=5000)
