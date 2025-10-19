from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from hashlib import sha256

conn = sqlite3.connect('database.db')
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        password TEXT NOT NULL,
        nama_lengkap TEXT NOT NULL
    )
""")
conn.commit()

# Menambahkan admin pertama kali
cursor.execute("INSERT INTO admin (username, password, nama_lengkap) VALUES (?, ?, ?)",
               ('admin', sha256('admin123'.encode()).hexdigest(), 'Admin User'))
conn.commit()
conn.close()


app = Flask(__name__)

# Database connection
def get_db_connection():
    conn = sqlite3.connect('database.db')  # Menggunakan SQLite untuk penyimpanan sederhana
    conn.row_factory = sqlite3.Row
    return conn

# Fungsi untuk menambahkan akun admin pertama kali
def add_admin_account():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM admin WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO admin (username, password, nama_lengkap) VALUES (?, ?, ?)", 
                       ('admin', sha256('admin123'.encode()).hexdigest(), 'Admin User'))
        conn.commit()
    conn.close()

# Halaman login
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin WHERE username = ? AND password = ?", 
                       (username, sha256(password.encode()).hexdigest()))
        user = cursor.fetchone()
        conn.close()

        if user:
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Incorrect Username or Password")
    return render_template('login.html')

# Halaman setelah login berhasil
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

if __name__ == '__main__':
    add_admin_account()  # Menambahkan akun admin pertama kali jika belum ada
    app.run(debug=True)