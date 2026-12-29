import { useState } from 'react';
import { apiFetch, setToken } from '../api';

export default function AuthModal({ onClose, onSuccess, notify }) {
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({
    nom: '',
    prenom: '',
    email: '',
    mot_de_passe: '',
    ville: 'Casablanca',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const path = mode === 'login' ? '/api/auth/login' : '/api/auth/register';
      const body =
        mode === 'login'
          ? { email: form.email, mot_de_passe: form.mot_de_passe }
          : form;
      const data = await apiFetch(path, {
        method: 'POST',
        body: JSON.stringify(body),
      });
      setToken(data.access_token);
      onSuccess(data.user);
      notify(mode === 'login' ? `Bienvenue ${data.user.prenom} !` : 'Compte créé et synchronisé avec Neo4j !');
      onClose();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="modal-backdrop" style={{ zIndex: 75 }} onClick={onClose}>
      <div className="modal modal-sm" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose} aria-label="Fermer">✕</button>
        <h2 style={{ fontSize: 30, marginBottom: 4 }}>
          {mode === 'login' ? 'Connexion ZINORA' : 'Créer un compte'}
        </h2>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, marginTop: 0, marginBottom: 16 }}>
          {mode === 'login'
            ? 'Accédez à vos recommandations, favoris et commandes.'
            : 'Votre profil sera enregistré dans MongoDB et synchronisé dans Neo4j.'}
        </p>

        <div className="tabs">
          <button
            type="button"
            className={`nav-btn ${mode === 'login' ? 'active' : ''}`}
            onClick={() => { setMode('login'); setError(''); }}
          >
            Connexion
          </button>
          <button
            type="button"
            className={`nav-btn ${mode === 'register' ? 'active' : ''}`}
            onClick={() => { setMode('register'); setError(''); }}
          >
            Inscription
          </button>
        </div>

        {error && <div className="alert alert-warn">{error}</div>}

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {mode === 'register' && (
            <div className="split-2" style={{ gap: 10 }}>
              <div className="field">
                <label>Prénom</label>
                <input
                  className="input"
                  required
                  value={form.prenom}
                  onChange={(e) => setForm({ ...form, prenom: e.target.value })}
                />
              </div>
              <div className="field">
                <label>Nom</label>
                <input
                  className="input"
                  required
                  value={form.nom}
                  onChange={(e) => setForm({ ...form, nom: e.target.value })}
                />
              </div>
            </div>
          )}

          <div className="field">
            <label>Email</label>
            <input
              className="input"
              type="email"
              required
              placeholder="salma@zinora.ma"
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
            />
          </div>

          <div className="field">
            <label>Mot de passe</label>
            <input
              className="input"
              type="password"
              required
              minLength={6}
              value={form.mot_de_passe}
              onChange={(e) => setForm({ ...form, mot_de_passe: e.target.value })}
            />
          </div>

          {mode === 'register' && (
            <div className="field">
              <label>Ville</label>
              <input
                className="input"
                value={form.ville}
                onChange={(e) => setForm({ ...form, ville: e.target.value })}
              />
            </div>
          )}

          <button className="btn btn-primary" type="submit" disabled={loading} style={{ marginTop: 6 }}>
            {loading ? 'Chargement...' : mode === 'login' ? 'Se connecter' : "S'inscrire"}
          </button>
        </form>

        {mode === 'login' && (
          <div className="alert alert-info" style={{ marginTop: 16, marginBottom: 0, fontSize: 12.5 }}>
            <strong>Comptes démo :</strong><br />
            Cliente active : <code>salma@zinora.ma</code><br />
            Cliente Cold Start : <code>aya@zinora.ma</code><br />
            Administrateur : <code>admin@zinora.ma</code>
          </div>
        )}
      </div>
    </div>
  );
}
