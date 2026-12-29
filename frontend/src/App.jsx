import { useEffect, useState } from 'react';
import { apiFetch, getToken, setToken } from './api';
import AuthModal from './components/AuthModal';
import AdminView, { CompareAlgorithmsPanel } from './components/AdminView';
import {
  CartAndOrdersView,
  CatalogueView,
  CompleteLookView,
  HomeView,
  ProductDetailModal,
  ProfileView,
  RecommendationsView,
} from './components/CustomerViews';

export default function App() {
  const [page, setPage] = useState('home');
  const [user, setUser] = useState(null);
  const [produits, setProduits] = useState([]);
  const [categories, setCategories] = useState([]);
  const [favoris, setFavoris] = useState([]);
  const [panier, setPanier] = useState({ articles: [], total: 0 });
  const [commandes, setCommandes] = useState([]);
  const [showAuth, setShowAuth] = useState(false);
  const [detailCode, setDetailCode] = useState(null);
  const [toast, setToast] = useState(null);

  function notify(msg, isError = false) {
    setToast({ msg, isError });
    setTimeout(() => setToast(null), 3200);
  }

  async function loadCatalogue() {
    try {
      const [p, c] = await Promise.all([apiFetch('/api/produits'), apiFetch('/api/categories')]);
      setProduits(p);
      setCategories(c);
    } catch (err) {
      notify(`Backend inaccessible (${err.message}). Vérifiez uvicorn sur le port 8000.`, true);
    }
  }

  async function loadUserData() {
    try {
      const [fav, pan, cmd] = await Promise.all([
        apiFetch('/api/favoris'),
        apiFetch('/api/panier'),
        apiFetch('/api/commandes/mes-commandes'),
      ]);
      setFavoris(fav);
      setPanier(pan);
      setCommandes(cmd);
    } catch {
      /* ignore */
    }
  }

  useEffect(() => {
    loadCatalogue();
    if (getToken()) {
      apiFetch('/api/auth/me')
        .then((u) => { setUser(u); return loadUserData(); })
        .catch(() => setToken(null));
    }
  }, []);

  async function handleLoginSuccess(u) {
    setUser(u);
    await loadUserData();
    if (u.role === 'admin') setPage('admin');
  }

  function handleLogout() {
    setToken(null);
    setUser(null);
    setFavoris([]);
    setPanier({ articles: [], total: 0 });
    setCommandes([]);
    setPage('home');
    notify('Déconnecté.');
  }

  const favCodes = new Set(favoris.map((f) => f.code));

  async function handleToggleFav(code) {
    if (!user) {
      setDetailCode(null);
      setShowAuth(true);
      notify('Connectez-vous pour gérer vos favoris.');
      return;
    }
    try {
      if (favCodes.has(code)) {
        await apiFetch(`/api/favoris/${code}`, { method: 'DELETE' });
        notify('Retiré des favoris.');
      } else {
        await apiFetch(`/api/favoris/${code}`, { method: 'POST' });
        notify('Ajouté aux favoris (synchronisé dans Neo4j) !');
      }
      await loadUserData();
    } catch (err) { notify(err.message, true); }
  }

  async function handleAddCart(code) {
    if (!user) {
      setDetailCode(null);
      setShowAuth(true);
      notify('Connectez-vous pour ajouter un produit au panier.');
      return false;
    }
    try {
      const updated = await apiFetch('/api/panier', {
        method: 'POST',
        body: JSON.stringify({ produit_code: code, quantite: 1 }),
      });
      setPanier(updated);
      notify('✓ Produit ajouté au panier !');
      return true;
    } catch (err) {
      notify(err.message, true);
      return false;
    }
  }

  async function handleRemoveCart(code) {
    try {
      const updated = await apiFetch(`/api/panier/${code}`, { method: 'DELETE' });
      setPanier(updated);
    } catch (err) { notify(err.message, true); }
  }

  async function handleCheckout() {
    try {
      const cmd = await apiFetch('/api/commandes', { method: 'POST' });
      notify(`Commande ${cmd.code} confirmée (${cmd.total} DH) et synchronisée dans Neo4j !`);
      await loadUserData();
      await loadCatalogue();
    } catch (err) { notify(err.message, true); }
  }

  const cartCount = panier.articles.reduce((sum, a) => sum + a.quantite, 0);

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <header className="navbar">
        <div className="navbar-inner">
          <button type="button" className="brand" onClick={() => setPage('home')}>
            <span className="brand-mark">Z</span>
            <span className="brand-name">ZINORA</span>
          </button>

          <nav className="nav-links">
            <button type="button" className={`nav-btn ${page === 'home' ? 'active' : ''}`} onClick={() => setPage('home')}>Accueil</button>
            <button type="button" className={`nav-btn ${page === 'catalogue' ? 'active' : ''}`} onClick={() => setPage('catalogue')}>Catalogue</button>
            <button type="button" className={`nav-btn ${page === 'reco' ? 'active' : ''}`} onClick={() => setPage('reco')}>Pour Vous</button>
            <button type="button" className={`nav-btn ${page === 'look' ? 'active' : ''}`} onClick={() => setPage('look')}>Complete My Look</button>
            <button type="button" className={`nav-btn ${page === 'compare' ? 'active' : ''}`} onClick={() => setPage('compare')}>Comparaison</button>
            {user?.role === 'admin' && (
              <button type="button" className={`nav-btn ${page === 'admin' ? 'active' : ''}`} onClick={() => setPage('admin')}>Admin</button>
            )}
          </nav>

          <div className="nav-actions">
            <button type="button" className={`nav-btn ${page === 'cart' ? 'active' : ''}`} onClick={() => setPage('cart')}>
              Panier {cartCount > 0 && <span className="badge-count">{cartCount}</span>}
            </button>
            {user ? (
              <>
                <button type="button" className={`nav-btn ${page === 'profile' ? 'active' : ''}`} onClick={() => setPage('profile')}>
                  {user.prenom}
                </button>
                <button type="button" className="btn btn-secondary btn-sm" onClick={handleLogout}>Quitter</button>
              </>
            ) : (
              <button type="button" className="btn btn-primary btn-sm" onClick={() => setShowAuth(true)}>
                Connexion
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="container" style={{ flex: 1, width: '100%' }}>
        {page === 'home' && (
          <HomeView
            produits={produits}
            favCodes={favCodes}
            onToggleFav={handleToggleFav}
            onAddCart={handleAddCart}
            onOpenDetail={setDetailCode}
            onNavigate={setPage}
          />
        )}
        {page === 'catalogue' && (
          <CatalogueView
            categories={categories}
            favCodes={favCodes}
            onToggleFav={handleToggleFav}
            onAddCart={handleAddCart}
            onOpenDetail={setDetailCode}
          />
        )}
        {page === 'reco' && (
          <RecommendationsView
            user={user}
            favCodes={favCodes}
            onToggleFav={handleToggleFav}
            onAddCart={handleAddCart}
            onOpenDetail={setDetailCode}
          />
        )}
        {page === 'look' && (
          <CompleteLookView
            favCodes={favCodes}
            onToggleFav={handleToggleFav}
            onAddCart={handleAddCart}
            onOpenDetail={setDetailCode}
          />
        )}
        {page === 'compare' && <CompareAlgorithmsPanel />}
        {page === 'cart' && (
          <CartAndOrdersView
            user={user}
            panier={panier}
            commandes={commandes}
            onRemoveCart={handleRemoveCart}
            onCheckout={handleCheckout}
            onOpenAuth={() => setShowAuth(true)}
          />
        )}
        {page === 'profile' && (
          <ProfileView
            user={user}
            favoris={favoris}
            favCodes={favCodes}
            onToggleFav={handleToggleFav}
            onAddCart={handleAddCart}
            onOpenDetail={setDetailCode}
            onUserUpdated={setUser}
            onOpenAuth={() => setShowAuth(true)}
            notify={notify}
          />
        )}
        {page === 'admin' && (
          <AdminView
            user={user}
            categories={categories}
            onRefreshCatalogue={loadCatalogue}
            notify={notify}
          />
        )}
      </main>

      <footer className="footer">
        <strong>ZINORA</strong> — Projet 6 NoSQL (EMSI 4IIR) · Propulsé par <strong>MongoDB</strong>, <strong>Neo4j</strong>, <strong>FastAPI</strong> &amp; <strong>React</strong>
      </footer>

      {detailCode && (
        <ProductDetailModal
          code={detailCode}
          user={user}
          isFav={favCodes.has(detailCode)}
          onClose={() => setDetailCode(null)}
          onToggleFav={handleToggleFav}
          onAddCart={handleAddCart}
          onOpenDetail={setDetailCode}
          onGoToCart={() => setPage('cart')}
          notify={notify}
        />
      )}
      {showAuth && (
        <AuthModal onClose={() => setShowAuth(false)} onSuccess={handleLoginSuccess} notify={notify} />
      )}
      {toast && <div className={`toast ${toast.isError ? 'error' : ''}`}>{toast.msg}</div>}
    </div>
  );
}
