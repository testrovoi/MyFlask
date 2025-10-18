from flask import Flask, request, render_template
from flask import jsonify
from flask_cors import CORS
from flasgger import Swagger

import sqlite3

app = Flask(__name__)
CORS(app)
# http://127.0.0.1:5000/apidocs/
swagger = Swagger(app)

DB_PATH = 'qa_test.db'


@app.route('/')
def index():
    return render_template('form.html')


@app.route('/initdb')
def initdb():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    return 'Базу створено!'


@app.route('/insert', methods=['POST'])
def insert():
    name = request.form['name']
    email = request.form['email']

    # INSERT
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
    conn.commit()

    # SELECT
    cursor.execute("SELECT name, email FROM users WHERE email=?", (email,))
    result = cursor.fetchone()
    conn.close()

    # ASSERT (умовна перевірка)
    assert result[0] == name and result[1] == email, "Дані не збігаються!"

    return f"Запис додано: {result[0]} – {result[1]}"


@app.route('/api/users', methods=['GET'])
def get_users():
    """
        Хочеш список всіх користувачів? Тримай!
        ---
        responses:
          200:
            description: Список користувачів
            schema:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  name:
                    type: string
                  email:
                    type: string
        """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email FROM users")
    rows = cursor.fetchall()
    conn.close()

    users = []
    for row in rows:
        users.append({
            "id": row[0],
            "name": row[1],
            "email": row[2]
        })

    return jsonify(users)


@app.route('/api/users', methods=['POST'])
def add_user():
    """
    А давай додамо нового користувача
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - name
            - email
          properties:
            name:
              type: string
            email:
              type: string
    responses:
      201:
        description: Користувача успішно додано
        schema:
          type: object
          properties:
            id:
              type: integer
            message:
              type: string
            name:
              type: string
            email:
              type: string
    """
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Користувача додано!",
        "id": user_id,
        "name": name,
        "email": email
    }), 201


@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """
    Щось не те з цим користувачем. Давай виправимо його
    ---
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
        description: ID користувача
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - name
            - email
          properties:
            name:
              type: string
            email:
              type: string
    responses:
      200:
        description: Користувача оновлено
        schema:
          type: object
          properties:
            id:
              type: integer
            name:
              type: string
            email:
              type: string
      404:
        description: Користувача не знайдено
    """
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET name = ?, email = ? WHERE id = ?", (name, email, user_id))
    conn.commit()

    # Отримуємо оновленого користувача
    cursor.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,))
    updated_user = cursor.fetchone()
    conn.close()

    if updated_user:
        return jsonify({
            "id": updated_user[0],
            "name": updated_user[1],
            "email": updated_user[2]
        })
    else:
        return jsonify({"error": "Користувача не знайдено"}), 404


@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    """
    Навіщо він потрібен? Видаляємо користувача!
    ---
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
        description: ID користувача
    responses:
      200:
        description: Користувача видалено
        schema:
          type: object
          properties:
            message:
              type: string
      404:
        description: Користувача не знайдено
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Користувача видалено!"})


if __name__ == '__main__':
    app.run(debug=True)

