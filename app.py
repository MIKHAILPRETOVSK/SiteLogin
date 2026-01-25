"""
Login System by - Gabriel Antunes - Sistema de Autenticação
Backend completo com Flask, SQLite, bcrypt e envio de email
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

# Configuração para o arquivo na Raiz do projeto
app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = secrets.token_hex(32)  # Chave secura para sessões
CORS(app)

# Configurações de email (Seguro para Render/Koyeb)
# Use variáveis de ambiente no painel do host: EMAIL_ADDRESS e EMAIL_PASSWORD
EMAIL_ADDRESS = os.environ.get("EMAIL_ADDRESS", "gabrielantunes1603@gmail.com")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD", "osffnaprzshxyzsw")
SITE_NAME = "Login System by - Gabriel Antunes"

# Timezone do Brasil
BRAZIL_TZ = pytz.timezone('America/Sao_Paulo')

# Caminho do banco de dados na raiz
DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'users.db')

# ==================== FUNÇÕES AUXILIARES ====================

def get_brazil_time():
    """Retorna a data/hora atual no fuso horário de Brasília"""
    return datetime.now(BRAZIL_TZ)

# ==================== BANCO DE DADOS ====================

def init_db():
    """Inicializa o banco de dados com as tabelas necessárias"""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabela de usuários
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_verified INTEGER DEFAULT 0,
            created_at TIMESTAMP
        )
    ''')
    
    # Tabela de códigos de verificação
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
    """Retorna uma conexão com o banco de dados"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# ==================== DECORADORES ====================

def login_required(f):
    """Decorator para proteger rotas que requerem autenticação"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== FUNÇÕES DE EMAIL ====================

def send_verification_email(email, code):
    """Envia email de verificação com Forçamento de IPv4 para Render"""
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("ERRO: EMAIL_ADDRESS ou EMAIL_PASSWORD não estão configurados.")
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
        
        import socket
        
        # ESTRATÉGIA NUCLEAR: Forçar resolução DNS para IPv4
        print(f"Tentando enviar email para {email} via smtp.gmail.com (Forçando IPv4)...")
        
        try:
            # Tenta obter o IP do Gmail para evitar que o Render tente usar IPv6
            gmail_ipv4 = socket.gethostbyname('smtp.gmail.com')
            print(f"IP resolvido: {gmail_ipv4}")
            
            # TENTATIVA 1: Porta 587 (TLS) com IP Direto
            server = smtplib.SMTP(gmail_ipv4, 587, timeout=30)
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
            server.quit()
            print("Email enviado com sucesso via Porta 587!")
            return True
            
        except Exception as e1:
            print(f"Porta 587 falhou: {e1}. Tentando backup Porta 465...")
            
            # TENTATIVA 2: Porta 465 (SSL)
            server = smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=30)
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
            server.quit()
            print("Email enviado com sucesso via Porta 465!")
            return True

    except Exception as e:
        print(f"ERRO CRÍTICO FINAL: {str(e)}")
        return False

# ==================== ROTAS DE PÁGINAS ====================

@app.route('/')
def index():
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login_page'))

@app.route('/login')
def login_page():
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/register')
def register_page():
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/verify')
def verify_page():
    if 'pending_verification' not in session:
        return redirect(url_for('login_page'))
    return render_template('verify.html')

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', 
                       (session['user_email'],)).fetchone()
    conn.close()
    
    if not user:
        session.clear()
        return redirect(url_for('login_page'))
    
    return render_template('dashboard.html', user=dict(user))

# ==================== API ENDPOINTS ====================

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400
    
    if len(password) < 6:
        return jsonify({'success': False, 'message': 'A senha deve ter pelo menos 6 caracteres'}), 400
    
    if password != confirm_password:
        return jsonify({'success': False, 'message': 'As senhas não coincidem'}), 400
    
    conn = get_db_connection()
    existing_user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    if existing_user:
        conn.close()
        return jsonify({'success': False, 'message': 'Este email já está cadastrado'}), 400
    
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    created_at = get_brazil_time().strftime('%Y-%m-%d %H:%M:%S')
    
    try:
        conn.execute('INSERT INTO users (email, password_hash, is_verified, created_at) VALUES (?, ?, 0, ?)',
                    (email, password_hash, created_at))
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Erro ao criar conta'}), 500
    
    verification_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
    expires_at = get_brazil_time() + timedelta(minutes=15)
    
    conn.execute('''
        INSERT INTO verification_codes (email, code, expires_at) 
        VALUES (?, ?, ?)
    ''', (email, verification_code, expires_at))
    conn.commit()
    conn.close()
    
    if send_verification_email(email, verification_code):
        session['pending_verification'] = email
        return jsonify({
            'success': True, 
            'message': 'Conta criada! Verifique seu email para ativar.',
            'redirect': '/verify'
        })
    else:
        return jsonify({
            'success': False, 
            'message': 'Erro ao enviar email. Verifique as configurações do servidor.'
        }), 500

@app.route('/api/verify', methods=['POST'])
def api_verify():
    data = request.json
    code = data.get('code', '').strip()
    
    if 'pending_verification' not in session:
        return jsonify({'success': False, 'message': 'Sessão inválida'}), 400
    
    email = session['pending_verification']
    conn = get_db_connection()
    verification = conn.execute('''
        SELECT * FROM verification_codes 
        WHERE email = ? AND code = ? AND used = 0
        ORDER BY created_at DESC LIMIT 1
    ''', (email, code)).fetchone()
    
    if not verification:
        conn.close()
        return jsonify({'success': False, 'message': 'Código inválido ou expirado'}), 400
    
    from datetime import datetime as dt
    expires_at = dt.fromisoformat(verification['expires_at'])
    if expires_at.tzinfo:
        expires_at = expires_at.replace(tzinfo=None)
    current_time = get_brazil_time().replace(tzinfo=None)
    
    if current_time > expires_at:
        conn.close()
        return jsonify({'success': False, 'message': 'Código inválido ou expirado'}), 400
    
    conn.execute('UPDATE verification_codes SET used = 1 WHERE id = ?', (verification['id'],))
    conn.execute('UPDATE users SET is_verified = 1 WHERE email = ?', (email,))
    conn.commit()
    conn.close()
    
    session.pop('pending_verification', None)
    session['user_email'] = email
    
    return jsonify({'success': True, 'message': 'Conta verificada!', 'redirect': '/dashboard'})

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    
    if not user or not bcrypt.checkpw(password.encode('utf-8'), user['password_hash']):
        return jsonify({'success': False, 'message': 'Email ou senha incorretos'}), 401
    
    if not user['is_verified']:
        return jsonify({'success': False, 'message': 'Conta não verificada.'}), 401
    
    session['user_email'] = user['email']
    return jsonify({'success': True, 'message': 'Bem-vindo!', 'redirect': '/dashboard'})

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True, 'redirect': '/login'})

@app.route('/api/resend-code', methods=['POST'])
def api_resend_code():
    if 'pending_verification' not in session:
        return jsonify({'success': False, 'message': 'Sessão inválida'}), 400
    
    email = session['pending_verification']
    verification_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
    expires_at = get_brazil_time() + timedelta(minutes=15)
    
    conn = get_db_connection()
    conn.execute('INSERT INTO verification_codes (email, code, expires_at) VALUES (?, ?, ?)', 
                (email, verification_code, expires_at))
    conn.commit()
    conn.close()
    
    if send_verification_email(email, verification_code):
        return jsonify({'success': True, 'message': 'Código reenviado!'})
    return jsonify({'success': False, 'message': 'Erro ao reenviar.'}), 500

# ==================== INICIALIZAÇÃO ====================

init_db()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
