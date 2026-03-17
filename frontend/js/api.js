/* ── CONFIG ──────────────────────────────────────────── */
const BASE = 'http://localhost:8000/api/v1';

/* ── AUTH HELPERS ────────────────────────────────────── */
function getToken() { return localStorage.getItem('ak_token'); }
function getUser()  { const u = localStorage.getItem('ak_user'); return u ? JSON.parse(u) : null; }
function setAuth(token, user) {
  localStorage.setItem('ak_token', token);
  localStorage.setItem('ak_user', JSON.stringify(user));
}
function clearAuth() {
  localStorage.removeItem('ak_token');
  localStorage.removeItem('ak_user');
}
function isLoggedIn() { return !!getToken(); }

/* ── CORE FETCH ──────────────────────────────────────── */
async function apiFetch(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  const token = getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;
  if (options.body instanceof FormData) delete headers['Content-Type'];

  let res;
  try {
    res = await fetch(BASE + path, { ...options, headers });
  } catch (_) {
    /* Network / CORS / server-down error */
    throw new Error(
      '⚠️ Cannot reach the server.\n' +
      'Please start the backend:\n' +
      'uvicorn app.main:app --reload --port 8000'
    );
  }

  if (res.status === 204) return null;

  let data;
  try { data = await res.json(); } catch (_) { data = {}; }

  if (!res.ok) {
    const msg = typeof data.detail === 'string'
      ? data.detail
      : Array.isArray(data.detail)
        ? data.detail.map(e => e.msg).join(', ')
        : JSON.stringify(data);
    throw new Error(msg);
  }
  return data;
}

/* ── API ─────────────────────────────────────────────── */
const API = {
  health: {
    check: () => apiFetch('/health'),
  },
  auth: {
    register: (body) => apiFetch('/auth/register', { method: 'POST', body: JSON.stringify(body) }),
    login:    (body) => apiFetch('/auth/login',    { method: 'POST', body: JSON.stringify(body) }),
  },
  profile: {
    me:             () => apiFetch('/profile/me'),
    getSettings:    () => apiFetch('/profile/settings'),
    updateSettings: (b) => apiFetch('/profile/settings', { method: 'PUT', body: JSON.stringify(b) }),
  },
  addresses: {
    list:   ()      => apiFetch('/addresses/'),
    create: (b)     => apiFetch('/addresses/', { method: 'POST', body: JSON.stringify(b) }),
    delete: (id)    => apiFetch(`/addresses/${id}`, { method: 'DELETE' }),
  },
  products: {
    list: (cat, q) => {
      const params = new URLSearchParams();
      if (cat) params.set('category', cat);
      if (q)   params.set('q', q);
      const qs = params.toString();
      return apiFetch('/products/' + (qs ? `?${qs}` : ''));
    },
    get: (id) => apiFetch(`/products/${id}`),
  },
  cart: {
    list:   ()         => apiFetch('/cart/'),
    add:    (b)        => apiFetch('/cart/', { method: 'POST', body: JSON.stringify(b) }),
    update: (id, b)    => apiFetch(`/cart/${id}`, { method: 'PUT', body: JSON.stringify(b) }),
    remove: (id)       => apiFetch(`/cart/${id}`, { method: 'DELETE' }),
  },
  orders: {
    place: (b)  => apiFetch('/orders/', { method: 'POST', body: JSON.stringify(b) }),
    list:  ()   => apiFetch('/orders/'),
    get:   (id) => apiFetch(`/orders/${id}`),
  },
  recipes: {
    generateText: (b)  => apiFetch('/recipes/generate/text', { method: 'POST', body: JSON.stringify(b) }),
    ocrExtract:   (fd) => apiFetch('/recipes/ocr/extract', { method: 'POST', body: fd, headers: {} }),
    generateOcr:  (b)  => apiFetch('/recipes/generate/from-ocr', { method: 'POST', body: JSON.stringify(b) }),
    history:      ()   => apiFetch('/recipes/history'),
  },
  blogs: {
    list:        ()         => apiFetch('/blogs/'),
    get:         (id)       => apiFetch(`/blogs/${id}`),
    create:      (b)        => apiFetch('/blogs/', { method: 'POST', body: JSON.stringify(b) }),
    update:      (id, b)    => apiFetch(`/blogs/${id}`, { method: 'PUT', body: JSON.stringify(b) }),
    delete:      (id)       => apiFetch(`/blogs/${id}`, { method: 'DELETE' }),
    uploadImage: (id, fd)   => apiFetch(`/blogs/${id}/images`, { method: 'POST', body: fd, headers: {} }),
  },
};
