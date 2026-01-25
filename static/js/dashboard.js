/**
 * Dashboard Page - JavaScript
 * Gerencia o dashboard e logout
 */

document.addEventListener('DOMContentLoaded', function() {
    const logoutBtn = document.getElementById('logoutBtn');
    const memberSinceDiv = document.getElementById('memberSince');
    
    // Formatar data de criação da conta
    if (memberSinceDiv) {
        const dateText = memberSinceDiv.textContent;
        try {
            // Como agora o backend envia o horário já ajustado para Brasília,
            // garantimos que o JS trate a string como local para não haver deslocamento.
            const date = new Date(dateText.replace(' ', 'T')); 
            const formattedDate = date.toLocaleDateString('pt-BR', {
                day: '2-digit',
                month: 'long',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
            memberSinceDiv.textContent = formattedDate;
        } catch (error) {
            // Se houver erro na formatação, manter o texto original
            console.log('Erro ao formatar data:', error);
        }
    }
    
    // Logout
    logoutBtn.addEventListener('click', async function() {
        // Confirmar logout
        if (!confirm('Tem certeza que deseja sair?')) {
            return;
        }
        
        // Desabilitar botão
        logoutBtn.disabled = true;
        logoutBtn.style.opacity = '0.6';
        
        try {
            const response = await fetch('/api/logout', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            });
            
            const data = await response.json();
            
            if (data.success) {
                // Redirecionar para login
                window.location.href = data.redirect;
            } else {
                alert('Erro ao fazer logout. Tente novamente.');
                logoutBtn.disabled = false;
                logoutBtn.style.opacity = '1';
            }
        } catch (error) {
            alert('Erro ao conectar com o servidor. Tente novamente.');
            logoutBtn.disabled = false;
            logoutBtn.style.opacity = '1';
        }
    });
    
    // Animação de entrada
    animateElements();
});

function animateElements() {
    // Animar cards de informação
    const infoRows = document.querySelectorAll('.info-row');
    infoRows.forEach((row, index) => {
        setTimeout(() => {
            row.style.animation = `slideUp 0.6s ease forwards`;
        }, index * 100);
    });
}
