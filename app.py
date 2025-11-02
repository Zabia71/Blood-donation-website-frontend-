from flask import Flask, render_template, request, redirect, session
import sqlite3
from dotenv import load_dotenv
import os
import webbrowser

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Secret key for session handling
app.secret_key = os.getenv("SECRET_KEY", "default_secret_key")

# Connect to SQLite database (auto-create)
db = sqlite3.connect("blood_donation.db", check_same_thread=False)
cursor = db.cursor()

# Create users table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL
)
''')

# Create blood_data table
cursor.execute('''
CREATE TABLE IF NOT EXISTS blood_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    blood_group TEXT NOT NULL,
    available_units INTEGER NOT NULL
)
''')

# Insert default admin user
cursor.execute("SELECT COUNT(*) FROM users")
if cursor.fetchone()[0] == 0:
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ('admin', '1234'))
    db.commit()

# Insert blood group data if not exists
cursor.execute("SELECT COUNT(*) FROM blood_data")
if cursor.fetchone()[0] == 0:
    blood_samples = [
        ('A+', 10),
        ('A-', 6),
        ('B+', 8),
        ('B-', 4),
        ('O+', 12),
        ('O-', 5),
        ('AB+', 3),
        ('AB-', 2)
    ]
    cursor.executemany("INSERT INTO blood_data (blood_group, available_units) VALUES (?, ?)", blood_samples)
    db.commit()


@app.route('/')
def login_page():
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = cursor.fetchone()

    if user:
        session['user'] = username
        return redirect('/blood_info')
    else:
        return "<h3 style='color:red;text-align:center;'>Invalid login credentials!<br><a href='/'>Try Again</a></h3>"


@app.route('/blood_info')
def blood_info():
    if 'user' not in session:
        return redirect('/')
    cursor.execute("SELECT * FROM blood_data")
    data = cursor.fetchall()
    return render_template('blood_info.html', data=data, username=session['user'])


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


if __name__ == '__main__':
    webbrowser.open("http://127.0.0.1:5000")
    app.run(debug=True, use_reloader=False)

