function showToast(msg, type = 'success') {
  let t = document.getElementById('toast');
  if (!t) {
    t = document.createElement('div');
    t.id = 'toast';
    t.className = 'toast';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.className = `toast ${type} show`;
  clearTimeout(t._timer);
  t._timer = setTimeout(() => t.classList.remove('show'), 3200);
}

function formatPrice(p) { return '₹' + parseFloat(p).toFixed(2); }

function formatDate(d) {
  return new Date(d).toLocaleDateString('en-IN', { day:'2-digit', month:'short', year:'numeric' });
}

function getCategoryEmoji(cat) {
  const map = {
    All: '🛒',
    Vegetables: '🥦', Grains: '🌾', Meat: '🍗', Dairy: '🧀',
    Spices: '🌶️', Oils: '🫒', Pulses: '🫘', Fruits: '🍎',
    Seafood: '🐟', Snacks: '🍿', Beverages: '🥤',
    Eggs: '🥚', Condiments: '🧂', Bakery: '🥐', Herbs: '🌿',
    Nuts: '🥜',
  };
  return map[cat] || '🛒';
}

function requireAuth() {
  if (!isLoggedIn()) {
    window.location.href = '../pages/login.html';
    return false;
  }
  return true;
}

function updateNavAuth() {
  const user = getUser();
  const loginBtn = document.getElementById('nav-login');
  const userMenu = document.getElementById('nav-user');
  if (!loginBtn || !userMenu) return;
  if (user) {
    loginBtn.style.display = 'none';
    userMenu.style.display = 'flex';
    const nameEl = document.getElementById('nav-username');
    if (nameEl) nameEl.textContent = user.username;
  } else {
    loginBtn.style.display = 'block';
    userMenu.style.display = 'none';
  }
}

function logout() {
  clearAuth();
  window.location.href = '../index.html';
}

async function updateCartBadge() {
  const badge = document.getElementById('cart-badge');
  if (!badge || !isLoggedIn()) return;
  try {
    const items = await API.cart.list();
    const total = items.reduce((s, i) => s + i.quantity, 0);
    badge.textContent = total;
    badge.style.display = total > 0 ? 'flex' : 'none';
  } catch {}
}
