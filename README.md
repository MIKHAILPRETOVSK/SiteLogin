# 🔐 GABRIEL ANTUNES - Sistema de Autenticação

Sistema completo de autenticação com login, registro, verificação por email e dashboard. Desenvolvido com Flask (backend) e HTML/CSS/JavaScript puro (frontend).

## ✨ Características

- 🎨 **Design Moderno**: Interface elegante com tema escuro, gradientes roxo/vermelho
- 🔒 **Segurança**: Hash de senhas com bcrypt, proteção de rotas, validações
- 📧 **Verificação por Email**: Sistema completo com código de 6 dígitos
- ⚡ **Validações em Tempo Real**: Feedback instantâneo para o usuário
- 📱 **Totalmente Responsivo**: Funciona perfeitamente em qualquer dispositivo
- 🎭 **Animações Suaves**: Transições e animações profissionais

## 📁 Estrutura do Projeto

```
SITE LOGIN 2.0/
├── backend/
│   └── app.py                 # Backend Flask completo
├── templates/
│   ├── login.html             # Página de login
│   ├── register.html          # Página de registro
│   ├── verify.html            # Página de verificação
│   ├── dashboard.html         # Dashboard do usuário
│   └── email_template.html    # Template do email de verificação
├── static/
│   ├── css/
│   │   └── style.css          # Estilos CSS (tema escuro moderno)
│   └── js/
│       ├── login.js           # Lógica da página de login
│       ├── register.js        # Lógica da página de registro
│       ├── verify.js          # Lógica da página de verificação
│       └── dashboard.js       # Lógica do dashboard
├── database/
│   └── users.db               # Banco SQLite (criado automaticamente)
├── requirements.txt           # Dependências Python
└── README.md                  # Este arquivo
```

## 🚀 Como Rodar o Projeto

### Pré-requisitos

- Python 3.8 ou superior instalado
- Conta Gmail para envio de emails

### Passo 1: Instalar Dependências

Abra o terminal na pasta do projeto e execute:

```bash
pip install -r requirements.txt
```

### Passo 2: Configurar Email

⚠️ **IMPORTANTE**: Você precisa configurar o envio de emails no arquivo `backend/app.py`.

1. Abra o arquivo `backend/app.py`
2. Localize as linhas 19-20:

```python
EMAIL_ADDRESS = "seu_email@gmail.com"  # Substitua pelo seu email
EMAIL_PASSWORD = "sua_senha_app"       # Use senha de aplicativo do Gmail
```

3. **Como obter a senha de aplicativo do Gmail:**
   - Acesse: https://myaccount.google.com/security
   - Ative a verificação em duas etapas (se ainda não estiver ativada)
   - Vá em "Senhas de app": https://myaccount.google.com/apppasswords
   - Selecione "App: Email" e "Dispositivo: Outro (nome personalizado)"
   - Digite um nome (ex: "Sistema de Login")
   - Clique em "Gerar"
   - Copie a senha gerada (16 caracteres)
   - Cole em `EMAIL_PASSWORD`

4. Substitua `EMAIL_ADDRESS` pelo seu email do Gmail

### Passo 3: Executar o Servidor

No terminal, execute:

```bash
cd backend
python app.py
```

Você verá uma mensagem como:

```
╔══════════════════════════════════════════════════════════╗
║          GABRIEL ANTUNES - Sistema de Autenticação      ║
╠══════════════════════════════════════════════════════════╣
║  Servidor rodando em: http://localhost:5000              ║
║                                                          ║
║  IMPORTANTE: Configure seu email no arquivo app.py      ║
║  - EMAIL_ADDRESS                                         ║
║  - EMAIL_PASSWORD (use senha de aplicativo do Gmail)    ║
╚══════════════════════════════════════════════════════════╝
```

### Passo 4: Acessar o Sistema

Abra seu navegador e acesse:

```
http://localhost:5000
```

## 📝 Como Usar

### 1. Criar uma Conta

1. Na página inicial, clique em "Criar conta"
2. Preencha seu email e senha (mínimo 6 caracteres)
3. Confirme a senha
4. Clique em "Criar Conta"
5. Um código de verificação será enviado para seu email

### 2. Verificar Email

1. Abra seu email
2. Copie o código de 6 dígitos recebido
3. Cole na página de verificação
4. Clique em "Verificar Código"
5. Você será redirecionado para o dashboard

### 3. Fazer Login

1. Na página de login, digite seu email e senha
2. Clique em "Entrar"
3. Você será redirecionado para o dashboard

### 4. Dashboard

No dashboard você verá:
- Mensagem de boas-vindas
- Seu email
- Status da conta (Verificado)
- Data e hora de criação da conta
- Botão "Sair" para fazer logout

## 🎨 Personalizações

### Alterar Cores

Edite o arquivo `static/css/style.css` e modifique as variáveis CSS:

```css
:root {
    --color-primary: #8a2be2;      /* Roxo principal */
    --color-primary-dark: #6a0dad;  /* Roxo escuro */
    --color-secondary: #dc143c;     /* Vermelho */
    --color-accent: #ff1744;        /* Vermelho accent */
}
```

### Alterar Nome do Site

Edite o arquivo `backend/app.py` linha 21:

```python
SITE_NAME = "GABRIEL ANTUNES"  # Altere aqui
```

## 🔒 Recursos de Segurança

- ✅ Hash de senhas com bcrypt
- ✅ Proteção contra SQL injection (usando parametrização)
- ✅ Sessões seguras com chave secreta aleatória
- ✅ Validação de email e senha no frontend e backend
- ✅ Códigos de verificação com expiração (15 minutos)
- ✅ Proteção de rotas (apenas usuários autenticados acessam dashboard)
- ✅ Validação de força de senha em tempo real
- ✅ Cooldown de 60 segundos para reenvio de código

## 🛠️ Tecnologias Utilizadas

### Backend
- **Flask**: Framework web Python
- **SQLite**: Banco de dados leve e eficiente
- **bcrypt**: Criptografia de senhas
- **smtplib**: Envio de emails

### Frontend
- **HTML5**: Estrutura semântica
- **CSS3**: Estilos modernos (Flexbox, Grid, Animações)
- **JavaScript**: Validações e interatividade

## 📧 Template de Email

O email de verificação é:
- ✅ Responsivo
- ✅ Design moderno e profissional
- ✅ Código em destaque
- ✅ Informações claras sobre segurança
- ✅ Branding consistente com o site

## ❓ Solução de Problemas

### Erro ao enviar email

**Problema**: "Erro ao enviar email de verificação"

**Solução**:
1. Verifique se configurou o `EMAIL_ADDRESS` e `EMAIL_PASSWORD` corretamente
2. Certifique-se de usar uma senha de aplicativo do Gmail (não a senha normal)
3. Verifique sua conexão com a internet
4. Confirme que a verificação em duas etapas está ativada no Gmail

### Erro ao instalar dependências

**Problema**: Erro ao executar `pip install -r requirements.txt`

**Solução**:
1. Certifique-se de ter Python 3.8+ instalado: `python --version`
2. Atualize o pip: `python -m pip install --upgrade pip`
3. Tente instalar novamente

### Banco de dados não é criado

**Problema**: Erro relacionado ao banco de dados

**Solução**:
1. Certifique-se de que a pasta `database/` existe
2. O banco será criado automaticamente na primeira execução
3. Verifique permissões de escrita na pasta

## 📄 Licença

Este projeto foi desenvolvido como um sistema de autenticação completo e funcional.

## 👨‍💻 Desenvolvimento

Sistema desenvolvido com foco em:
- Arquitetura limpa e organizada
- Código bem comentado e documentado
- Segurança e boas práticas
- UX/UI moderna e profissional
- Responsividade total

---

## 🎯 Funcionalidades Implementadas

- [x] Sistema de registro de usuários
- [x] Validação de email e senha
- [x] Hash seguro de senhas
- [x] Geração de código de verificação de 6 dígitos
- [x] Envio de email HTML profissional
- [x] Verificação de código com expiração
- [x] Sistema de login
- [x] Proteção de rotas
- [x] Dashboard do usuário
- [x] Sistema de logout
- [x] Validações em tempo real
- [x] Indicador de força de senha
- [x] Confirmação de senha
- [x] Reenvio de código com cooldown
- [x] Design responsivo
- [x] Animações suaves
- [x] Feedback visual para erros
- [x] Tema escuro moderno

---

**Desenvolvido com ❤️ e muita atenção aos detalhes!**
