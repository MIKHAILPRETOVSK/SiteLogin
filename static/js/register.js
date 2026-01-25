/**
 * Register Page - JavaScript
 * Gerencia o formulário de registro com validação em tempo real
 */

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('registerForm');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    const submitBtn = document.getElementById('submitBtn');
    const messageDiv = document.getElementById('message');
    const passwordStrengthDiv = document.getElementById('passwordStrength');
    const passwordMatchDiv = document.getElementById('passwordMatch');
    
    // Validação de força da senha em tempo real
    passwordInput.addEventListener('input', function() {
        const password = passwordInput.value;
        
        if (password.length === 0) {
            passwordStrengthDiv.className = 'password-strength';
            passwordStrengthDiv.textContent = '';
            return;
        }
        
        const strength = getPasswordStrength(password);
        
        if (strength === 'weak') {
            passwordStrengthDiv.className = 'password-strength weak';
            passwordStrengthDiv.textContent = '⚠️ Senha fraca - Use mais caracteres';
        } else if (strength === 'medium') {
            passwordStrengthDiv.className = 'password-strength medium';
            passwordStrengthDiv.textContent = '⚡ Senha média - Adicione números ou símbolos';
        } else {
            passwordStrengthDiv.className = 'password-strength strong';
            passwordStrengthDiv.textContent = '✓ Senha forte';
        }
    });
    
    // Validação de confirmação de senha em tempo real
    confirmPasswordInput.addEventListener('input', checkPasswordMatch);
    passwordInput.addEventListener('input', checkPasswordMatch);
    
    function checkPasswordMatch() {
        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;
        
        if (confirmPassword.length === 0) {
            passwordMatchDiv.className = 'password-match';
            passwordMatchDiv.textContent = '';
            return;
        }
        
        if (password === confirmPassword) {
            passwordMatchDiv.className = 'password-match match';
            passwordMatchDiv.textContent = '✓ As senhas coincidem';
        } else {
            passwordMatchDiv.className = 'password-match no-match';
            passwordMatchDiv.textContent = '✗ As senhas não coincidem';
        }
    }
    
    // Submissão do formulário
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Limpar mensagens anteriores
        hideMessage();
        
        // Validação
        const email = emailInput.value.trim();
        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;
        
        if (!email || !password || !confirmPassword) {
            showMessage('Por favor, preencha todos os campos', 'error');
            return;
        }
        
        if (!isValidEmail(email)) {
            showMessage('Por favor, insira um email válido', 'error');
            return;
        }
        
        if (password.length < 6) {
            showMessage('A senha deve ter pelo menos 6 caracteres', 'error');
            return;
        }
        
        if (password !== confirmPassword) {
            showMessage('As senhas não coincidem', 'error');
            return;
        }
        
        // Desabilitar botão e mostrar loading
        setLoading(true);
        
        try {
            const response = await fetch('/api/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    email: email,
                    password: password,
                    confirm_password: confirmPassword
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                showMessage(data.message, 'success');
                
                // Aguardar antes de redirecionar
                setTimeout(() => {
                    window.location.href = data.redirect;
                }, 1500);
            } else {
                showMessage(data.message, 'error');
                setLoading(false);
            }
        } catch (error) {
            showMessage('Erro ao conectar com o servidor. Tente novamente.', 'error');
            setLoading(false);
        }
    });
    
    // Funções auxiliares
    function getPasswordStrength(password) {
        if (password.length < 6) return 'weak';
        
        let strength = 0;
        
        // Critérios de força
        if (password.length >= 8) strength++;
        if (/[a-z]/.test(password) && /[A-Z]/.test(password)) strength++;
        if (/\d/.test(password)) strength++;
        if (/[^a-zA-Z\d]/.test(password)) strength++;
        
        if (strength <= 1) return 'weak';
        if (strength <= 2) return 'medium';
        return 'strong';
    }
    
    function showMessage(text, type) {
        messageDiv.textContent = text;
        messageDiv.className = `message ${type} show`;
    }
    
    function hideMessage() {
        messageDiv.className = 'message';
        messageDiv.textContent = '';
    }
    
    function setLoading(isLoading) {
        if (isLoading) {
            submitBtn.disabled = true;
            submitBtn.classList.add('loading');
        } else {
            submitBtn.disabled = false;
            submitBtn.classList.remove('loading');
        }
    }
    
    function isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }
    
    // Remover mensagem ao digitar
    emailInput.addEventListener('input', hideMessage);
    passwordInput.addEventListener('input', hideMessage);
    confirmPasswordInput.addEventListener('input', hideMessage);
});
