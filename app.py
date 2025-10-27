from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS usuarios (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nombre TEXT,
                        correo TEXT,
                        tipo TEXT DEFAULT 'usuario'
                    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS reclamos (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        id_usuario INTEGER,
                        asunto TEXT,
                        descripcion TEXT,
                        fecha TEXT,
                        estado TEXT DEFAULT 'pendiente'
                    )''')
    conn.execute('''CREATE TABLE IF NOT EXISTS respuestas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        id_reclamo INTEGER,
                        contenido TEXT,
                        fecha_respuesta TEXT
                    )''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    conn = get_db_connection()
    reclamos = conn.execute('SELECT * FROM reclamos').fetchall()
    conn.close()
    return render_template('index.html', reclamos=reclamos)

@app.route('/reclamo_nuevo', methods=['GET', 'POST'])
def reclamo_nuevo():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        asunto = request.form['asunto']
        descripcion = request.form['descripcion']

        conn = get_db_connection()
        conn.execute('INSERT INTO usuarios (nombre, correo) VALUES (?, ?)', (nombre, correo))
        user_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
        conn.execute('INSERT INTO reclamos (id_usuario, asunto, descripcion, fecha) VALUES (?, ?, ?, ?)',
                     (user_id, asunto, descripcion, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    return render_template('reclamo_nuevo.html')


# ---------- PANEL ADMINISTRADOR ----------
@app.route('/admin')
def admin():
    conn = get_db_connection()
    reclamos = conn.execute('''SELECT r.*, u.nombre, u.correo 
                               FROM reclamos r JOIN usuarios u ON r.id_usuario = u.id''').fetchall()
    conn.close()
    return render_template('admin.html', reclamos=reclamos)


# ---------- RESPONDER RECLAMO ----------
@app.route('/responder/<int:id>', methods=['POST'])
def responder(id):
    contenido = request.form['respuesta']
    conn = get_db_connection()
    conn.execute('INSERT INTO respuestas (id_reclamo, contenido, fecha_respuesta) VALUES (?, ?, ?)',
                 (id, contenido, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.execute("UPDATE reclamos SET estado = 'resuelto' WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))


if __name__ == '__main__':
    app.run(debug=True)
