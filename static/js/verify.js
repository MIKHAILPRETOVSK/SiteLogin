/**
 * Verify Page - JavaScript
 * Gerencia a verificação de código com reenvio e validação
 */

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('verifyForm');
    const codeInput = document.getElementById('code');
    const submitBtn = document.getElementById('submitBtn');
    const messageDiv = document.getElementById('message');
    const resendLink = document.getElementById('resendLink');
    const resendTimer = document.getElementById('resendTimer');
    const countdownSpan = document.getElementById('countdown');
    
    let canResend = true;
    let countdownInterval = null;
    
    // Auto-foco no input
    codeInput.focus();
    
    // Permitir apenas números no input
    codeInput.addEventListener('input', function(e) {
        this.value = this.value.replace(/[^0-9]/g, '');
        hideMessage();
    });
    
    // Submissão do formulário
    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Limpar mensagens anteriores
        hideMessage();
        
        // Validação
        const code = codeInput.value.trim();
        
        if (!code) {
            showMessage('Por favor, digite o código de verificação', 'error');
            return;
        }
        
        if (code.length !== 6) {
            showMessage('O código deve ter exatamente 6 dígitos', 'error');
            return;
        }
        
        // Desabilitar botão e mostrar loading
        setLoading(true);
        
        try {
            const response = await fetch('/api/verify', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    code: code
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
                codeInput.value = '';
                codeInput.focus();
            }
        } catch (error) {
            showMessage('Erro ao conectar com o servidor. Tente novamente.', 'error');
            setLoading(false);
        }
    });
    
    // Reenviar código
    resendLink.addEventListener('click', async function(e) {
        e.preventDefault();
        
        if (!canResend) {
            return;
        }
        
        hideMessage();
        
        try {
            const response = await fetch('/api/resend-code', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                showMessage(data.message, 'success');
                startResendCooldown();
            } else {
                showMessage(data.message, 'error');
            }
        } catch (error) {
            showMessage('Erro ao reenviar código. Tente novamente.', 'error');
        }
    });
    
    // Funções auxiliares
    function startResendCooldown() {
        canResend = false;
        resendLink.style.pointerEvents = 'none';
        resendLink.style.opacity = '0.5';
        resendLink.style.display = 'none';
        resendTimer.style.display = 'block';
        
        let secondsLeft = 60;
        countdownSpan.textContent = secondsLeft;
        
        countdownInterval = setInterval(() => {
            secondsLeft--;
            countdownSpan.textContent = secondsLeft;
            
            if (secondsLeft <= 0) {
                clearInterval(countdownInterval);
                canResend = true;
                resendLink.style.pointerEvents = 'auto';
                resendLink.style.opacity = '1';
                resendLink.style.display = 'inline';
                resendTimer.style.display = 'none';
            }
        }, 1000);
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
});
