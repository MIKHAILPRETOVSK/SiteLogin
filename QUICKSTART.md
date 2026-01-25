# ⚡ GUIA RÁPIDO - Instalação em 3 Passos

## 📦 Passo 1: Instalar Dependências

```bash
pip install -r requirements.txt
```

## ⚙️ Passo 2: Configurar Email Gmail

Edite o arquivo `backend/app.py` (linhas 19-20):

```python
EMAIL_ADDRESS = "seu_email@gmail.com"      # Seu email
EMAIL_PASSWORD = "abcd efgh ijkl mnop"     # Senha de app (16 caracteres)
```

### Como obter senha de aplicativo Gmail:

1. Acesse: https://myaccount.google.com/apppasswords
2. Ative verificação em duas etapas (se necessário)
3. Selecione "App: Email" e "Dispositivo: Outro"
4. Copie a senha gerada (16 caracteres)
5. Cole em `EMAIL_PASSWORD`

## 🚀 Passo 3: Executar

```bash
cd backend
python app.py
```

Acesse: **http://localhost:5000**

---

## ✅ Pronto!

O sistema está funcionando. Agora você pode:

1. **Criar conta** → Digite email e senha
2. **Verificar email** → Use o código de 6 dígitos recebido
3. **Fazer login** → Entre com suas credenciais
4. **Acessar dashboard** → Veja suas informações

---

## 🆘 Problemas?

### Email não envia?
- ✓ Verifique se usou senha de aplicativo (não a senha normal)
- ✓ Confirme que verificação em duas etapas está ativa
- ✓ Teste sua conexão com internet

### Erro ao instalar?
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Porta 5000 em uso?
Edite `backend/app.py` (última linha):
```python
app.run(debug=True, host='0.0.0.0', port=8080)  # Altere para 8080
```

---

**🎯 Tudo funcionando? Divirta-se!**
