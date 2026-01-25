from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import resend
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
import random
import os
import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your_secret_key_here')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///site_v2.db')
if app.config['SQLALCHEMY_DATABASE_URI'].startswith("postgres://"):
    app.config['SQLALCHEMY_DATABASE_URI'] = app.config['SQLALCHEMY_DATABASE_URI'].replace("postgres://", "postgresql://", 1)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Resend API Configuration
resend.api_key = os.environ.get('RESEND_API_KEY')

# Flask-Mail Configuration (Fallback for Local Development)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'gabrielantunes1603@gmail.com'
app.config['MAIL_PASSWORD'] = 'povmgsoexiawktra'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
mail = Mail(app)

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class VerificationCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    code = db.Column(db.String(6), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        # If user is already authenticated, show the dashboard
        return render_template('dashboard.html')
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            if not user.is_verified:
                flash('Please verify your email first.', 'warning')
                return redirect(url_for('verify_code', email=email))
            
            login_user(user)
            # Render login template with success flag to trigger JS redirect
            return render_template('login.html', success_login=True)
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
            
    return render_template('login.html')

# Helper function to send email
def send_verification_email(email, code):
    try:
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Arial', sans-serif; background-color: #f4f4f4; margin: 0; padding: 0; }}
                .container {{ max-width: 600px; margin: 30px auto; background-color: #ffffff; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #1a0b2e 0%, #ff0000 100%); padding: 30px; text-align: center; color: white; }}
                .header h1 {{ margin: 0; font-size: 24px; font-weight: 600; }}
                .content {{ padding: 40px; text-align: center; color: #333; }}
                .code-box {{ background-color: #f8f9fa; border: 2px dashed #ff0000; padding: 20px; font-size: 32px; letter-spacing: 5px; font-weight: bold; color: #1a0b2e; margin: 20px 0; display: inline-block; border-radius: 5px; }}
                .footer {{ background-color: #f4f4f4; padding: 20px; text-align: center; font-size: 12px; color: #888; }}
                p {{ line-height: 1.6; font-size: 16px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Gabriel Antunes</h1>
                </div>
                <div class="content">
                    <p>Olá,</p>
                    <p>Obrigado por se cadastrar. Use o código abaixo para verificar sua conta:</p>
                    <div class="code-box">{code}</div>
                    <p>Este código expira em breve. Se você não solicitou este código, ignore este e-mail.</p>
                </div>
                <div class="footer">
                    &copy; 2026 Gabriel Antunes. Todos os direitos reservados.
                </div>
            </div>
        </body>
        </html>
        """
        
        # NOTE: For free tier Resend, you must send to the email you registered with or verify the domain.
        # "onboarding@resend.dev" is the default testing sender.
        
        if resend.api_key:
            # Use Resend if API Key is available (Production/Render)
            params = {
                "from": "Gabriel Antunes <onboarding@resend.dev>",
                "to": [email],
                "subject": "Seu Código de Verificação - Gabriel Antunes",
                "html": html_content
            }
            email_req = resend.Emails.send(params)
            return True
        else:
            # Use Flask-Mail (Gmail) as Fallback (Local Development)
            msg = Message('Seu Código de Verificação - Gabriel Antunes', sender=app.config['MAIL_USERNAME'], recipients=[email])
            msg.html = html_content
            mail.send(msg)
            return True
            
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('As senhas não coincidem.', 'danger')
            return redirect(url_for('register'))

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email já cadastrado. Faça login.', 'info')
            return redirect(url_for('login'))
            
        hashed_password = generate_password_hash(password)
        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        # Generate and send code
        code = str(random.randint(100000, 999999))
        verification = VerificationCode(email=email, code=code)
        db.session.add(verification)
        db.session.commit()
        
        if send_verification_email(email, code):
            # flash('Um código de verificação foi enviado para seu email.', 'info')
            pass
        else:
            flash(f'Erro ao enviar email (Modo Dev: Código {code})', 'warning')
            
        # return redirect(url_for('verify_code', email=email))
        return render_template('register.html', success_register=True, email=email)
        
    return render_template('register.html')

@app.route('/resend_code')
def resend_code():
    email = request.args.get('email')
    if not email:
        return redirect(url_for('login'))
        
    user = User.query.filter_by(email=email).first()
    if not user:
        flash('Usuário não encontrado.', 'danger')
        return redirect(url_for('register'))
        
    if user.is_verified:
        flash('Conta já verificada. Faça login.', 'info')
        return redirect(url_for('login'))

    code = str(random.randint(100000, 999999))
    verification = VerificationCode(email=email, code=code)
    db.session.add(verification)
    db.session.commit()
    
    if send_verification_email(email, code):
        flash('Novo código enviado com sucesso!', 'success')
    else:
        flash(f'Erro ao enviar email (Modo Dev: Código {code})', 'warning')
        
    return redirect(url_for('verify_code', email=email))

@app.route('/verify', methods=['GET', 'POST'])
def verify_code():
    email = request.args.get('email')
    
    if request.method == 'POST':
        email = request.form.get('email')
    
    if not email:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        entered_code = request.form.get('code')
        
        record = VerificationCode.query.filter_by(email=email).order_by(VerificationCode.created_at.desc()).first()
        
        if record and record.code == entered_code:
            user = User.query.filter_by(email=email).first()
            if user:
                user.is_verified = True
                db.session.commit()
                # Instead of flash and redirect, render verify with success
                return render_template('verify.html', email=email, success_verify=True)
        else:
            flash('Invalid or expired code.', 'danger')
            
    return render_template('verify.html', email=email)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
