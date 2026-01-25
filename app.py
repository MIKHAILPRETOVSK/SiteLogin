"""
Login System by - Gabriel Antunes - Sistema de Autenticação
Vercel-Compatible Version (Uses /tmp for SQLite)
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import sqlite3
import bcrypt
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import os
from functools import wraps
import pytz
import time

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = secrets.token_hex(32)
CORS(app)

# Configurações de email
EMAIL_ADDRESS = os.environ.get("EMAIL_ADDRESS", "gabrielantunes1603@gmail.com")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD", "osffnaprzshxyzsw")
SITE_NAME = "Login System by - Gabriel Antunes"

BRAZIL_TZ = pytz.timezone('America/Sao_Paulo')

# AJUSTE PARA VERCEL: O único lugar onde podemos escrever arquivos é a pasta /tmp
if os.environ.get('VERCEL'):
    DB_PATH = '/tmp/users.db'
else:
    DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'users.db')

def get_brazil_time():
    return datetime.now(BRAZIL_TZ)

# ==================== BANCO DE DADOS ====================

def init_db():
    """Inicializa o banco de dados. No Vercel, isso roda a cada requisição fria."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_verified INTEGER DEFAULT 0,
            created_at TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS verification_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            code TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL,
            used INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def get_db_connection():
    return sqlite3.connect(DB_PATH)

# Garantir que o banco existe antes de qualquer rota
init_db()

# ==================== FUNÇÕES DE EMAIL ====================

def send_verification_email(email, code):
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        return False
    try:
        template_path = os.path.join(os.path.dirname(__file__), 'templates', 'email_template.html')
        with open(template_path, 'r', encoding='utf-8') as f:
            html_template = f.read()
        
        html_content = html_template.replace('{{CODE}}', code).replace('{{SITE_NAME}}', SITE_NAME)
        
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'{SITE_NAME} - Código de Verificação'
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = email
        msg.attach(MIMEText(html_content, 'html'))
        
        # Vercel costuma funcionar bem com a Porta 587
        server = smtplib.SMTP('smtp.gmail.com', 587, timeout=20)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print(f"Erro Email: {str(e)}")
        return False

# ==================== ROTAS ====================

@app.route('/')
def index():
    if 'user_email' in session: return redirect(url_for('dashboard'))
    return redirect(url_for('login_page'))

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/verify')
def verify_page():
    if 'pending_verification' not in session: return redirect(url_for('login_page'))
    return render_template('verify.html')

@app.route('/dashboard')
def dashboard():
    if 'user_email' not in session: return redirect(url_for('login_page'))
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    user = conn.execute('SELECT * FROM users WHERE email = ?', (session['user_email'],)).fetchone()
    conn.close()
    return render_template('dashboard.html', user=dict(user))

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json
    email, password = data.get('email', '').lower(), data.get('password', '')
    
    conn = get_db_connection()
    if conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone():
        conn.close()
        return jsonify({'success': False, 'message': 'Email já cadastrado'}), 400
    
    pwd_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    now = get_brazil_time().strftime('%Y-%m-%d %H:%M:%S')
    
    try:
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)', (email, pwd_hash, now))
        code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
        exp = get_brazil_time() + timedelta(minutes=15)
        cursor.execute('INSERT INTO verification_codes (email, code, expires_at) VALUES (?, ?, ?)', (email, code, exp))
        conn.commit()
        
        if send_verification_email(email, code):
            session['pending_verification'] = email
            return jsonify({'success': True, 'redirect': '/verify'})
        return jsonify({'success': False, 'message': 'Erro ao enviar email'}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro DB: {str(e)}'}), 500
    finally:
        conn.close()

@app.route('/api/verify', methods=['POST'])
def api_verify():
    data = request.json
    code = data.get('code', '').strip()
    email = session.get('pending_verification')
    
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    v = conn.execute('SELECT * FROM verification_codes WHERE email=? AND code=? AND used=0', (email, code)).fetchone()
    
    if v:
        conn.execute('UPDATE users SET is_verified=1 WHERE email=?', (email,))
        conn.execute('UPDATE verification_codes SET used=1 WHERE id=?', (v['id'],))
        conn.commit()
        conn.close()
        session.pop('pending_verification', None)
        session['user_email'] = email
        return jsonify({'success': True, 'redirect': '/dashboard'})
    conn.close()
    return jsonify({'success': False, 'message': 'Código inválido'}), 400

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    email, password = data.get('email', '').lower(), data.get('password', '')
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    user = conn.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
    conn.close()
    if user and bcrypt.checkpw(password.encode(), user['password_hash']) and user['is_verified']:
        session['user_email'] = email
        return jsonify({'success': True, 'redirect': '/dashboard'})
    return jsonify({'success': False, 'message': 'Credenciais inválidas ou conta não verificada'}), 401

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True, 'redirect': '/login'})

if __name__ == '__main__':
    app.run(debug=True)
