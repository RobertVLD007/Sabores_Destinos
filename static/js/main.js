// Timeout for flash messages
setTimeout(() => {
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(f => f.style.display = 'none');
}, 5000);

// Mobile Menu
function toggleMobileMenu() {
    document.getElementById('mobileMenu').classList.toggle('active');
}
function closeMobileMenu() {
    document.getElementById('mobileMenu').classList.remove('active');
}

// Modals
let currentLocalForMap = null;
function openModal(local, img) {
    currentLocalForMap = local;
    document.getElementById('modal').classList.add('active');
    document.getElementById('modalImg').src = img;
    document.getElementById('modalTitle').textContent = local.nome || 'Local';
    document.getElementById('modalLocation').textContent = `${local.cidade || 'ES'}`;
    document.getElementById('modalType').textContent = local.tipo === 'turismo' ? 'Turismo' : 'Restaurante';
    document.getElementById('modalDescription').textContent = local.descricao || 'Excelente local.';
    document.getElementById('modalPrice').textContent = local.media_preco ? `R$ ${local.media_preco}` : 'Grátis';
    document.body.style.overflow = 'hidden';
    
    // Lazy Loading reativo (caso o usuário clique num marcador de mapa não enriquecido)
    if (img && img.includes('unsplash.com') && local.latitude && local.longitude) {
        document.getElementById('modalDescription').textContent = 'Buscando informações oficiais...';
        fetch(`/api/enriquecer?nome=${encodeURIComponent(local.nome)}&lat=${local.latitude}&lon=${local.longitude}`)
            .then(r => r.json())
            .then(data => {
                if (data.fotos && data.fotos.length > 0) {
                    document.getElementById('modalImg').src = data.fotos[0];
                }
                if (data.descricao) {
                    document.getElementById('modalDescription').textContent = data.descricao;
                }
                if (data.preco_str) {
                    document.getElementById('modalPrice').textContent = data.preco_str;
                }
            })
            .catch(e => console.error('Erro no Lazy Enrichment do Modal:', e));
    }
}
function closeModal(e) {
    if (e && e.target !== e.currentTarget) return;
    document.getElementById('modal').classList.remove('active');
    document.body.style.overflow = '';
}
function openInMaps() {
    if (currentLocalForMap && currentLocalForMap.latitude) {
        window.open(`https://www.google.com/maps/dir/?api=1&destination=${currentLocalForMap.latitude},${currentLocalForMap.longitude}`, '_blank');
    }
}

// Login Modal Tabs
function openLoginModal() {
    document.getElementById('loginModal').classList.add('active');
    document.body.style.overflow = 'hidden';
}
function closeLoginModal(e) {
    if (e && e.target !== e.currentTarget) return;
    document.getElementById('loginModal').classList.remove('active');
    document.body.style.overflow = '';
}
function showLoginTab(mode) {
    const form = document.getElementById('authForm');
    const nomeInput = document.getElementById('loginNome');
    if (mode === 'login') {
        form.action = "/api/auth/login";
        nomeInput.style.display = 'none';
        nomeInput.removeAttribute('required');
        document.getElementById('loginBtnText').textContent = 'Entrar';
        document.getElementById('loginTabLogin').classList.add('active');
        document.getElementById('loginTabRegister').classList.remove('active');
    } else {
        form.action = "/api/auth/register";
        nomeInput.style.display = 'block';
        nomeInput.setAttribute('required', 'true');
        document.getElementById('loginBtnText').textContent = 'Criar Conta';
        document.getElementById('loginTabLogin').classList.remove('active');
        document.getElementById('loginTabRegister').classList.add('active');
    }
}

// Scroll Chatbot to bottom
const chatMsgs = document.getElementById('chatbotMessages');
if(chatMsgs) { chatMsgs.scrollTop = chatMsgs.scrollHeight; }

// ==================== THEME TOGGLE ====================
function toggleTheme() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    
    // Trocar emoji
    const icon = document.getElementById('theme-icon');
    if (icon) {
        icon.textContent = newTheme === 'dark' ? '☀️' : '🌙';
    }
    
    // Trocar tile do mapa se existir na página (Leaflet)
    if (typeof map !== 'undefined' && typeof tileLayer !== 'undefined') {
        map.removeLayer(tileLayer);
        const newTileUrl = newTheme === 'dark'
            ? 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png'
            : 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png';
        tileLayer = L.tileLayer(newTileUrl, {
            attribution: '© OpenStreetMap © CARTO'
        }).addTo(map);
    }
}

// Carregar tema salvo
(function() {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', savedTheme);
    const icon = document.getElementById('theme-icon');
    if (icon) icon.textContent = savedTheme === 'dark' ? '☀️' : '🌙';
})();
