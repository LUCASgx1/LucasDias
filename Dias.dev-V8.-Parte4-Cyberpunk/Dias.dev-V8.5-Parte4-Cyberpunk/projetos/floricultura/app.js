// ============================================================
// FLORICULTURA HEINZ — app.js
// Sistemas: Carrinho, Chat, Menu Lateral, Busca, Toast
// ============================================================

// ---------- DADOS DOS PRODUTOS ----------
const PRODUCTS = [
    { id: 1, name: "Buquê de Rosas",       price: 89.90,  icon: "🌹", cat: "buques"  },
    { id: 2, name: "Buquê de Tulipas",     price: 79.90,  icon: "🌷", cat: "buques"  },
    { id: 3, name: "Buquê Primavera",      price: 99.90,  icon: "💐", cat: "buques"  },
    { id: 4, name: "Arranjo Tropical",     price: 120.00, icon: "🌺", cat: "arranjos" },
    { id: 5, name: "Arranjo de Girassóis", price: 85.00,  icon: "🌻", cat: "arranjos" },
    { id: 6, name: "Arranjo Romântico",    price: 140.00, icon: "🌸", cat: "arranjos" },
    { id: 7, name: "Vaso de Orquídeas",    price: 149.90, icon: "🪷", cat: "vasos"   },
    { id: 8, name: "Vaso de Bromélias",    price: 69.90,  icon: "🪴", cat: "vasos"   },
    { id: 9, name: "Cesta de Flores",      price: 159.90, icon: "🧺", cat: "cestas"  },
    { id:10, name: "Cesta Romantica",      price: 189.90, icon: "🎁", cat: "cestas"  },
  ];
  
  // ---------- CARRINHO ----------
  let cart = JSON.parse(localStorage.getItem('heinz_cart') || '[]');
  
  function saveCart() {
    localStorage.setItem('heinz_cart', JSON.stringify(cart));
  }
  
  function addToCart(productId) {
    const product = PRODUCTS.find(p => p.id === productId);
    if (!product) return;
    const existing = cart.find(i => i.id === productId);
    if (existing) {
      existing.qty++;
    } else {
      cart.push({ ...product, qty: 1 });
    }
    saveCart();
    updateCartCount();
    renderCart();
    showToast(`🌸 ${product.name} adicionado ao carrinho!`);
  }
  
  function removeFromCart(productId) {
    cart = cart.filter(i => i.id !== productId);
    saveCart();
    updateCartCount();
    renderCart();
  }
  
  function updateCartCount() {
    const el = document.getElementById('cart-count');
    if (el) {
      const total = cart.reduce((sum, i) => sum + i.qty, 0);
      el.textContent = total;
      el.style.display = total > 0 ? 'inline' : 'inline';
    }
  }
  
  function renderCart() {
    const body = document.getElementById('cartBody');
    const totalEl = document.getElementById('cartTotal');
    if (!body) return;
  
    if (cart.length === 0) {
      body.innerHTML = `
        <div class="cart-empty">
          <div class="cart-empty-icon">🛒</div>
          <p><strong>Seu carrinho está vazio.</strong></p>
          <small>Assim que você escolher um produto, ele aparecerá aqui!</small>
        </div>`;
      if (totalEl) totalEl.textContent = 'R$ 0,00';
      return;
    }
  
    let html = '';
    let total = 0;
    cart.forEach(item => {
      total += item.price * item.qty;
      html += `
        <div class="cart-item">
          <div class="cart-item-icon">${item.icon}</div>
          <div class="cart-item-info">
            <strong>${item.name}</strong>
            <span>R$ ${(item.price * item.qty).toFixed(2).replace('.', ',')} ${item.qty > 1 ? '(x' + item.qty + ')' : ''}</span>
          </div>
          <button class="cart-item-remove" onclick="removeFromCart(${item.id})">🗑</button>
        </div>`;
    });
    body.innerHTML = html;
    if (totalEl) totalEl.textContent = 'R$ ' + total.toFixed(2).replace('.', ',');
  }
  
  function openCart() {
    document.getElementById('cartModal')?.classList.add('open');
    document.getElementById('cartBg')?.classList.add('show');
  }
  function closeCart() {
    document.getElementById('cartModal')?.classList.remove('open');
    document.getElementById('cartBg')?.classList.remove('show');
  }
  
  function checkout() {
    if (cart.length === 0) {
      showToast('⚠️ Seu carrinho está vazio!');
      return;
    }
    showToast('✅ Pedido realizado com sucesso! Em breve entraremos em contato.');
    cart = [];
    saveCart();
    updateCartCount();
    renderCart();
    setTimeout(closeCart, 1500);
  }
  
  // ---------- MENU LATERAL ----------
  function toggleMenu() {
    const menu = document.getElementById('sideMenu');
    const overlay = document.getElementById('overlay');
    if (!menu) return;
    menu.classList.toggle('open');
    overlay.classList.toggle('show');
  }
  
  function toggleSub(el) {
    const sub = el.nextElementSibling;
    if (!sub) return;
    sub.classList.toggle('open');
    const arrow = el.querySelector('.arrow');
    if (arrow) arrow.textContent = sub.classList.contains('open') ? '▾' : '▸';
  }
  
  // ---------- CHAT ----------
  function openChat() {
    document.getElementById('chatModal')?.classList.add('open');
    document.getElementById('chatBg')?.classList.add('show');
  }
  function closeChat() {
    document.getElementById('chatModal')?.classList.remove('open');
    document.getElementById('chatBg')?.classList.remove('show');
  }
  
  function sendMessage() {
    const input = document.getElementById('chatInput');
    const msgs  = document.getElementById('chatMessages');
    if (!input || !msgs) return;
    const text = input.value.trim();
    if (!text) return;
  
    // User message
    const userDiv = document.createElement('div');
    userDiv.className = 'msg user-msg';
    userDiv.textContent = text;
    msgs.appendChild(userDiv);
    input.value = '';
    msgs.scrollTop = msgs.scrollHeight;
  
    // Bot reply
    setTimeout(() => {
      const botDiv = document.createElement('div');
      botDiv.className = 'msg agent-msg';
      botDiv.textContent = getBotReply(text);
      msgs.appendChild(botDiv);
      msgs.scrollTop = msgs.scrollHeight;
    }, 800);
  }
  
  function getBotReply(msg) {
    const lower = msg.toLowerCase();
    if (lower.includes('preço') || lower.includes('valor'))
      return 'Nossos preços variam de R$69,90 a R$189,90. Acesse nossa loja para ver todos! 🌸';
    if (lower.includes('entrega') || lower.includes('prazo'))
      return 'Entregamos em até 24h para sua cidade! 🚚🌷';
    if (lower.includes('pagamento') || lower.includes('pagar'))
      return 'Aceitamos PIX, cartão de crédito e boleto. 💳';
    if (lower.includes('oi') || lower.includes('olá') || lower.includes('ola'))
      return 'Olá! Fico feliz em te atender! Como posso ajudar? 🌺';
    return 'Obrigado pela mensagem! Nossa equipe responderá em breve. 🌸';
  }
  
  // ---------- BUSCA ----------
  function handleSearch() {
    const input  = document.getElementById('searchInput');
    const box    = document.getElementById('searchResults');
    if (!input || !box) return;
    const q = input.value.trim().toLowerCase();
    if (!q) { box.classList.remove('show'); return; }
  
    const matches = PRODUCTS.filter(p => p.name.toLowerCase().includes(q));
    if (!matches.length) { box.classList.remove('show'); return; }
  
    box.innerHTML = matches.map(p =>
      `<div class="search-item" onclick="window.location='loja.html?id=${p.id}'">${p.icon} ${p.name} — R$ ${p.price.toFixed(2).replace('.', ',')}</div>`
    ).join('');
    box.classList.add('show');
  }
  
  // Fechar busca ao clicar fora
  document.addEventListener('click', e => {
    const box = document.getElementById('searchResults');
    if (box && !e.target.closest('.search-bar')) box.classList.remove('show');
  });
  
  // ---------- TOAST ----------
  function showToast(msg) {
    let t = document.getElementById('heinzToast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'heinzToast';
      t.className = 'toast';
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(t._timer);
    t._timer = setTimeout(() => t.classList.remove('show'), 3000);
  }
  
  // ---------- INIT ----------
  document.addEventListener('DOMContentLoaded', () => {
    updateCartCount();
    renderCart();
  });