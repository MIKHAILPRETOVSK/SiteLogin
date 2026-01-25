"""
Login System Test - Sistema de Autenticação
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

app = Flask(__name__, template_folder='../templates', static_folder='../static')
app.secret_key = secrets.token_hex(32)  # Chave secura para sessões
CORS(app)

# Configurações de email usando variáveis de ambiente (Seguro para Hospedagem)
EMAIL_ADDRESS = os.environ.get("gabrielantunes1603@gmail.com")
EMAIL_PASSWORD = os.environ.get("osffnaprzshxyzsw")
SITE_NAME = "Login System by - Gabriel Antunes"

# Timezone do Brasil
BRAZIL_TZ = pytz.timezone('America/Sao_Paulo')

# Caminho do banco de dados
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'users.db')

# ==================== FUNÇÕES AUXILIARES ====================

def get_brazil_time():
    """Retorna a data/hora atual no fuso horário de Brasília"""
    return datetime.now(BRAZIL_TZ)

# ==================== BANCO DE DADOS ====================

def init_db():
    """Inicializa o banco de dados com as tabelas necessárias"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabela de usuários
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_verified INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
    """Envia email de verificação com código de 6 dígitos"""
    try:
        # Ler template de email
        with open(os.path.join(os.path.dirname(__file__), '..', 'templates', 'email_template.html'), 'r', encoding='utf-8') as f:
            html_template = f.read()
        
        # Substituir placeholders
        html_content = html_template.replace('{{CODE}}', code)
        html_content = html_content.replace('{{SITE_NAME}}', SITE_NAME)
        
        # Criar mensagem
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'{SITE_NAME} - Código de Verificação'
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = email
        
        # Adicionar HTML
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        # Enviar email
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Erro ao enviar email: {e}")
        return False

# ==================== ROTAS DE PÁGINAS ====================

@app.route('/')
def index():
    """Redireciona para login ou dashboard"""
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login_page'))

@app.route('/login')
def login_page():
    """Página de login"""
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/register')
def register_page():
    """Página de registro"""
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/verify')
def verify_page():
    """Página de verificação"""
    if 'pending_verification' not in session:
        return redirect(url_for('login_page'))
    return render_template('verify.html')

@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard do usuário autenticado"""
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
    """Endpoint para registro de novo usuário"""
    data = request.json
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    confirm_password = data.get('confirm_password', '')
    
    # Validações
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400
    
    if len(password) < 6:
        return jsonify({'success': False, 'message': 'A senha deve ter pelo menos 6 caracteres'}), 400
    
    if password != confirm_password:
        return jsonify({'success': False, 'message': 'As senhas não coincidem'}), 400
    
    conn = get_db_connection()
    
    # Verificar se email já existe
    existing_user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    if existing_user:
        conn.close()
        return jsonify({'success': False, 'message': 'Este email já está cadastrado'}), 400
    
    # Hash da senha
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    # Criar usuário (desativado por padrão) - salvando horário de Brasília explicitamente
    created_at = get_brazil_time().strftime('%Y-%m-%d %H:%M:%S')
    try:
        conn.execute('INSERT INTO users (email, password_hash, is_verified, created_at) VALUES (?, ?, 0, ?)',
                    (email, password_hash, created_at))
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': 'Erro ao criar conta'}), 500
    
    # Gerar código de verificação de 6 dígitos
    verification_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
    
    # Salvar código no banco (válido por 15 minutos) - usando horário de Brasília
    expires_at = get_brazil_time() + timedelta(minutes=15)
    
    conn.execute('''
        INSERT INTO verification_codes (email, code, expires_at) 
        VALUES (?, ?, ?)
    ''', (email, verification_code, expires_at))
    conn.commit()
    conn.close()
    
    # Enviar email de verificação
    email_sent = send_verification_email(email, verification_code)
    
    if not email_sent:
        return jsonify({
            'success': False, 
            'message': 'Erro ao enviar email de verificação. Verifique as configurações de email.'
        }), 500
    
    # Guardar email na sessão para a página de verificação
    session['pending_verification'] = email
    
    return jsonify({
        'success': True, 
        'message': 'Conta criada! Verifique seu email para ativar sua conta.',
        'redirect': '/verify'
    })

@app.route('/api/verify', methods=['POST'])
def api_verify():
    """Endpoint para verificação de código"""
    data = request.json
    code = data.get('code', '').strip()
    
    if 'pending_verification' not in session:
        return jsonify({'success': False, 'message': 'Sessão inválida'}), 400
    
    email = session['pending_verification']
    
    conn = get_db_connection()
    
    # Buscar código válido (comparando com horário local)
    verification = conn.execute('''
        SELECT * FROM verification_codes 
        WHERE email = ? AND code = ? AND used = 0
        ORDER BY created_at DESC LIMIT 1
    ''', (email, code)).fetchone()
    
    if not verification:
        conn.close()
        return jsonify({'success': False, 'message': 'Código inválido ou expirado'}), 400
    
    # Verificar se o código expirou (comparação manual com horário brasileiro)
    from datetime import datetime as dt
    expires_at = dt.fromisoformat(verification['expires_at'])
    # Remover timezone awareness para comparação
    if expires_at.tzinfo:
        expires_at = expires_at.replace(tzinfo=None)
    current_time = get_brazil_time().replace(tzinfo=None)
    
    if current_time > expires_at:
        conn.close()
        return jsonify({'success': False, 'message': 'Código inválido ou expirado'}), 400
    
    # Marcar código como usado
    conn.execute('UPDATE verification_codes SET used = 1 WHERE id = ?', 
                (verification['id'],))
    
    # Ativar usuário
    conn.execute('UPDATE users SET is_verified = 1 WHERE email = ?', (email,))
    conn.commit()
    conn.close()
    
    # Remover pending_verification e fazer login automático
    session.pop('pending_verification', None)
    session['user_email'] = email
    
    return jsonify({
        'success': True, 
        'message': 'Conta verificada com sucesso!',
        'redirect': '/dashboard'
    })

@app.route('/api/login', methods=['POST'])
def api_login():
    """Endpoint para login"""
    data = request.json
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    
    if not user:
        return jsonify({'success': False, 'message': 'Email ou senha incorretos'}), 401
    
    # Verificar senha
    if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash']):
        return jsonify({'success': False, 'message': 'Email ou senha incorretos'}), 401
    
    # Verificar se conta está verificada
    if not user['is_verified']:
        return jsonify({'success': False, 'message': 'Conta não verificada. Verifique seu email.'}), 401
    
    # Criar sessão
    session['user_email'] = user['email']
    
    return jsonify({
        'success': True, 
        'message': 'Login realizado com sucesso!',
        'redirect': '/dashboard'
    })

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Endpoint para logout"""
    session.clear()
    return jsonify({
        'success': True, 
        'message': 'Logout realizado com sucesso!',
        'redirect': '/login'
    })

@app.route('/api/resend-code', methods=['POST'])
def api_resend_code():
    """Endpoint para reenviar código de verificação"""
    if 'pending_verification' not in session:
        return jsonify({'success': False, 'message': 'Sessão inválida'}), 400
    
    email = session['pending_verification']
    
    # Gerar novo código
    verification_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
    
    # Salvar no banco - usando horário de Brasília
    expires_at = get_brazil_time() + timedelta(minutes=15)
    
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO verification_codes (email, code, expires_at) 
        VALUES (?, ?, ?)
    ''', (email, verification_code, expires_at))
    conn.commit()
    conn.close()
    
    # Enviar email
    email_sent = send_verification_email(email, verification_code)
    
    if not email_sent:
        return jsonify({'success': False, 'message': 'Erro ao enviar email'}), 500
    
    return jsonify({'success': True, 'message': 'Código reenviado com sucesso!'})

# ==================== INICIALIZAÇÃO ====================

if __name__ == '__main__':
    # Criar diretório do banco se não existir
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Inicializar banco de dados
    init_db()
    
    print(f"""
    ╔══════════════════════════════════════════════════════════╗
    ║          {SITE_NAME} - Sistema de Autenticação          ║
    ╠══════════════════════════════════════════════════════════╣
    ║  Servidor rodando em: http://localhost:5000              ║
    ║                                                          ║
    ║  IMPORTANTE: Configure seu email no arquivo app.py      ║
    ║  - EMAIL_ADDRESS                                         ║
    ║  - EMAIL_PASSWORD (use senha de aplicativo do Gmail)    ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
