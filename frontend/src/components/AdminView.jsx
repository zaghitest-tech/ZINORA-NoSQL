import { useEffect, useState } from 'react';
import { apiFetch } from '../api';

export function CompareAlgorithmsPanel() {
  const [data, setData] = useState(null);
  const [k, setK] = useState(3);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    apiFetch(`/api/recommendations/compare?k=${k}`)
      .then(setData)
      .finally(() => setLoading(false));
  }, [k]);

  if (loading || !data) return <div className="panel">Calcul de l&apos;évaluation Leave-One-Out...</div>;

  const col = data.resultats.collaboratif;
  const cnt = data.resultats.contenu;

  return (
    <div>
      <div className="panel">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
          <div>
            <span className="pillar-tag tag-gold">Évaluation réelle · Sans fuite de données</span>
            <h3 style={{ fontSize: 28, marginBottom: 4 }}>Collaboratif (Jaccard) vs Contenu (Cosinus)</h3>
            <p style={{ margin: 0, fontSize: 13, color: 'var(--muted)' }}>
              {data.methode_evaluation} · {data.nb_clients_evalues} clientes évaluées · Catalogue de {data.taille_catalogue} produits
            </p>
          </div>
          <select className="select" style={{ width: 120 }} value={k} onChange={(e) => setK(Number(e.target.value))}>
            {[1, 2, 3, 5].map((n) => <option key={n} value={n}>K = {n}</option>)}
          </select>
        </div>
      </div>

      <div className="split-2">
        <div className="panel">
          <h3 style={{ fontSize: 24, marginBottom: 14 }}>Precision@{k} &amp; Recall@{k}</h3>
          <div className="bar-row">
            <div className="bar-head"><span><strong>Collaboratif</strong> — Precision@{k}</span><strong>{col.precision_at_k}</strong></div>
            <div className="bar-track"><div className="bar-fill bar-fill-blue" style={{ width: `${Math.min(100, col.precision_at_k * 100)}%` }} /></div>
          </div>
          <div className="bar-row">
            <div className="bar-head"><span><strong>Contenu</strong> — Precision@{k}</span><strong>{cnt.precision_at_k}</strong></div>
            <div className="bar-track"><div className="bar-fill bar-fill-pink" style={{ width: `${Math.min(100, cnt.precision_at_k * 100)}%` }} /></div>
          </div>
          <div className="bar-row" style={{ marginTop: 18 }}>
            <div className="bar-head"><span><strong>Collaboratif</strong> — Recall@{k} ({col.hit_count}/{col.clients_evalues})</span><strong>{col.recall_at_k}</strong></div>
            <div className="bar-track"><div className="bar-fill bar-fill-blue" style={{ width: `${col.recall_at_k * 100}%` }} /></div>
          </div>
          <div className="bar-row">
            <div className="bar-head"><span><strong>Contenu</strong> — Recall@{k} ({cnt.hit_count}/{cnt.clients_evalues})</span><strong>{cnt.recall_at_k}</strong></div>
            <div className="bar-track"><div className="bar-fill bar-fill-pink" style={{ width: `${cnt.recall_at_k * 100}%` }} /></div>
          </div>
        </div>

        <div className="panel">
          <h3 style={{ fontSize: 24, marginBottom: 14 }}>Couverture &amp; Temps d&apos;exécution</h3>
          <div className="bar-row">
            <div className="bar-head"><span><strong>Collaboratif</strong> — Couverture</span><strong>{col.couverture_catalogue_pct} %</strong></div>
            <div className="bar-track"><div className="bar-fill bar-fill-blue" style={{ width: `${col.couverture_catalogue_pct}%` }} /></div>
          </div>
          <div className="bar-row">
            <div className="bar-head"><span><strong>Contenu</strong> — Couverture</span><strong>{cnt.couverture_catalogue_pct} %</strong></div>
            <div className="bar-track"><div className="bar-fill bar-fill-pink" style={{ width: `${cnt.couverture_catalogue_pct}%` }} /></div>
          </div>
          <div className="kpi-grid" style={{ marginTop: 18, marginBottom: 0 }}>
            <div className="kpi-card" style={{ padding: 14 }}>
              <div className="kpi-label">Temps Collaboratif</div>
              <div className="kpi-value" style={{ fontSize: 24 }}>{col.temps_moyen_ms} ms</div>
            </div>
            <div className="kpi-card" style={{ padding: 14 }}>
              <div className="kpi-label">Temps Contenu</div>
              <div className="kpi-value" style={{ fontSize: 24 }}>{cnt.temps_moyen_ms} ms</div>
            </div>
          </div>
        </div>
      </div>

      <div className="panel">
        <h3 style={{ fontSize: 24, marginBottom: 10 }}>Détail par cliente (Leave-One-Out)</h3>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Cliente</th>
                <th>Produit masqué</th>
                <th>Collaboratif Top-{k}</th>
                <th>Trouvé ?</th>
                <th>Contenu Top-{k}</th>
                <th>Trouvé ?</th>
              </tr>
            </thead>
            <tbody>
              {col.details.map((row, idx) => {
                const cntRow = cnt.details[idx];
                return (
                  <tr key={row.client_code}>
                    <td><strong>{row.prenom}</strong> ({row.client_code})</td>
                    <td><code>{row.produit_cache}</code></td>
                    <td>{row.top_k.join(', ') || '—'}</td>
                    <td>{row.trouve ? '✅' : '❌'}</td>
                    <td>{cntRow.top_k.join(', ') || '—'}</td>
                    <td>{cntRow.trouve ? '✅' : '❌'}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <div className="alert alert-info" style={{ marginTop: 14, marginBottom: 0 }}>
          <strong>Note méthodologique :</strong> {data.note_methodologique}
        </div>
      </div>
    </div>
  );
}

export default function AdminView({ user, categories, onRefreshCatalogue, notify }) {
  const [tab, setTab] = useState('dashboard');
  const [dash, setDash] = useState(null);
  const [produits, setProduits] = useState([]);
  const [commandes, setCommandes] = useState([]);
  const [avis, setAvis] = useState([]);
  const [assortiments, setAssortiments] = useState([]);
  const [newProd, setNewProd] = useState({
    nom: '', prix: 150, categorie: 'Bracelet', stock: 10, description: '',
    couleur: 'Dore', style: 'Traditionnel', matiere: 'Acier inoxydable', occasions: 'Mariage, Soiree',
  });
  const [newCat, setNewCat] = useState({ nom: '', description: '' });
  const [newAssort, setNewAssort] = useState({ produit_a: 'PROD-001', produit_b: 'PROD-008', score: 0.85, raison: '' });
  const [syncing, setSyncing] = useState(false);

  async function handleManualSync() {
    setSyncing(true);
    try {
      const res = await apiFetch('/api/admin/sync-neo4j', { method: 'POST' });
      const s = res.stats;
      notify(`✓ Neo4j synchronisé : ${s.produits} produits, ${s.clientes} clientes, ${s.commandes} commandes.`);
      loadAll();
    } catch (err) {
      notify(err.message, true);
    } finally {
      setSyncing(false);
    }
  }

  async function loadAll() {
    try {
      const [d, p, c, a, as] = await Promise.all([
        apiFetch('/api/admin/dashboard'),
        apiFetch('/api/produits'),
        apiFetch('/api/admin/commandes'),
        apiFetch('/api/admin/avis'),
        apiFetch('/api/admin/assortiments'),
      ]);
      setDash(d); setProduits(p); setCommandes(c); setAvis(a); setAssortiments(as);
    } catch (err) {
      notify(err.message, true);
    }
  }

  useEffect(() => {
    if (user?.role === 'admin') loadAll();
  }, [user]);

  if (user?.role !== 'admin') {
    return (
      <div className="panel" style={{ textAlign: 'center', padding: 36 }}>
        <h2>Espace Administrateur</h2>
        <p style={{ color: 'var(--muted)' }}>Connectez-vous avec le compte administrateur (<code>admin@zinora.ma</code>) pour gérer la boutique.</p>
      </div>
    );
  }

  async function addProduit(e) {
    e.preventDefault();
    try {
      await apiFetch('/api/produits', {
        method: 'POST',
        body: JSON.stringify({
          nom: newProd.nom,
          prix: Number(newProd.prix),
          categorie: newProd.categorie,
          stock: Number(newProd.stock),
          description: newProd.description,
          caracteristiques: { couleur: newProd.couleur, style: newProd.style, matiere: newProd.matiere },
          occasions: newProd.occasions.split(',').map((s) => s.trim()).filter(Boolean),
        }),
      });
      setNewProd({ ...newProd, nom: '', description: '' });
      notify('Produit ajouté dans MongoDB et synchronisé dans Neo4j !');
      loadAll();
      onRefreshCatalogue();
    } catch (err) { notify(err.message, true); }
  }

  async function delProduit(code) {
    try {
      await apiFetch(`/api/produits/${code}`, { method: 'DELETE' });
      notify(`${code} supprimé.`);
      loadAll();
      onRefreshCatalogue();
    } catch (err) { notify(err.message, true); }
  }

  async function addCat(e) {
    e.preventDefault();
    try {
      await apiFetch('/api/categories', { method: 'POST', body: JSON.stringify(newCat) });
      setNewCat({ nom: '', description: '' });
      notify('Catégorie créée.');
      loadAll();
      onRefreshCatalogue();
    } catch (err) { notify(err.message, true); }
  }

  async function delCat(code) {
    try {
      await apiFetch(`/api/categories/${code}`, { method: 'DELETE' });
      notify('Catégorie supprimée.');
      loadAll();
      onRefreshCatalogue();
    } catch (err) { notify(err.message, true); }
  }

  async function updateStatutCmd(code, statut) {
    try {
      await apiFetch(`/api/admin/commandes/${code}`, { method: 'PUT', body: JSON.stringify({ statut }) });
      notify(`Commande ${code} -> ${statut}`);
      loadAll();
    } catch (err) { notify(err.message, true); }
  }

  async function moderateAvis(code, statut) {
    try {
      await apiFetch(`/api/admin/avis/${code}`, { method: 'PUT', body: JSON.stringify({ statut }) });
      notify(`Avis ${code} -> ${statut}`);
      loadAll();
    } catch (err) { notify(err.message, true); }
  }

  async function addAssort(e) {
    e.preventDefault();
    try {
      await apiFetch('/api/admin/assortiments', {
        method: 'POST',
        body: JSON.stringify({ ...newAssort, score: Number(newAssort.score) }),
      });
      setNewAssort({ ...newAssort, raison: '' });
      notify('Assortiment ASSORTI_A enregistré dans Neo4j !');
      loadAll();
    } catch (err) { notify(err.message, true); }
  }

  async function delAssort(a, b) {
    try {
      await apiFetch(`/api/admin/assortiments/${a}/${b}`, { method: 'DELETE' });
      notify('Assortiment supprimé.');
      loadAll();
    } catch (err) { notify(err.message, true); }
  }

  const maxCA = dash?.top_produits?.[0]?.chiffre_affaires || 1;
  const resume = dash?.commandes_stats?.resume_global?.[0] || { total_commandes: 0, ca_total: 0, panier_moyen: 0 };

  return (
    <div>
      <div className="section-header">
        <div>
          <h2>Administration ZINORA</h2>
          <p>Statistiques MongoDB ($facet, $unwind, $group, $lookup), CRUD synchronisé et relations Neo4j</p>
        </div>
        <button type="button" className="btn btn-secondary btn-sm" disabled={syncing} onClick={handleManualSync}>
          {syncing ? 'Synchronisation...' : '🔄 Synchroniser Neo4j'}
        </button>
      </div>

      <div className="tabs">
        {[
          ['dashboard', 'Tableau de bord'],
          ['produits', 'Produits (CRUD)'],
          ['categories', 'Catégories'],
          ['commandes', 'Commandes'],
          ['avis', 'Avis'],
          ['assortiments', 'Assortiments Neo4j'],
          ['compare', 'Comparaison Algo'],
        ].map(([id, label]) => (
          <button key={id} type="button" className={`nav-btn ${tab === id ? 'active' : ''}`} onClick={() => setTab(id)}>
            {label}
          </button>
        ))}
      </div>

      {tab === 'dashboard' && dash && (
        <div>
          <div className="kpi-grid">
            <div className="kpi-card"><div className="kpi-label">Produits</div><div className="kpi-value">{dash.compteurs.produits}</div></div>
            <div className="kpi-card"><div className="kpi-label">Clientes</div><div className="kpi-value">{dash.compteurs.clientes}</div></div>
            <div className="kpi-card"><div className="kpi-label">Commandes</div><div className="kpi-value">{resume.total_commandes}</div></div>
            <div className="kpi-card"><div className="kpi-label">CA total</div><div className="kpi-value" style={{ color: 'var(--gold-dark)' }}>{resume.ca_total} DH</div></div>
            <div className="kpi-card"><div className="kpi-label">Panier moyen</div><div className="kpi-value" style={{ fontSize: 26 }}>{resume.panier_moyen} DH</div></div>
          </div>

          <div className="split-2">
            <div className="panel">
              <span className="pillar-tag tag-mongo">$unwind + $group</span>
              <h3 style={{ fontSize: 24, marginBottom: 14 }}>Top 5 produits (CA)</h3>
              {dash.top_produits.map((p) => (
                <div key={p._id} className="bar-row">
                  <div className="bar-head">
                    <span>{p.nom} ({p.quantite_vendue} vendus)</span>
                    <strong>{p.chiffre_affaires} DH</strong>
                  </div>
                  <div className="bar-track">
                    <div className="bar-fill" style={{ width: `${(p.chiffre_affaires / maxCA) * 100}%` }} />
                  </div>
                </div>
              ))}
            </div>
            <div className="panel">
              <span className="pillar-tag tag-mongo">$facet</span>
              <h3 style={{ fontSize: 24, marginBottom: 14 }}>Commandes par statut</h3>
              <table>
                <thead><tr><th>Statut</th><th>Nombre</th><th>Total</th></tr></thead>
                <tbody>
                  {dash.commandes_stats.par_statut.map((s) => (
                    <tr key={s._id}><td>{s._id}</td><td>{s.nb_commandes}</td><td><strong>{s.total_dh} DH</strong></td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {tab === 'produits' && (
        <div>
          <form className="panel" onSubmit={addProduit}>
            <h3 style={{ fontSize: 24, marginBottom: 12 }}>Ajouter un produit (MongoDB → Neo4j)</h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 10 }}>
              <input className="input" required placeholder="Nom" value={newProd.nom} onChange={(e) => setNewProd({ ...newProd, nom: e.target.value })} />
              <input className="input" type="number" required placeholder="Prix" value={newProd.prix} onChange={(e) => setNewProd({ ...newProd, prix: e.target.value })} />
              <select className="select" value={newProd.categorie} onChange={(e) => setNewProd({ ...newProd, categorie: e.target.value })}>
                {categories.map((c) => <option key={c.code} value={c.nom}>{c.nom}</option>)}
              </select>
              <input className="input" type="number" required placeholder="Stock" value={newProd.stock} onChange={(e) => setNewProd({ ...newProd, stock: e.target.value })} />
              <input className="input" placeholder="Couleur" value={newProd.couleur} onChange={(e) => setNewProd({ ...newProd, couleur: e.target.value })} />
              <input className="input" placeholder="Style" value={newProd.style} onChange={(e) => setNewProd({ ...newProd, style: e.target.value })} />
              <input className="input" placeholder="Matière" value={newProd.matiere} onChange={(e) => setNewProd({ ...newProd, matiere: e.target.value })} />
              <input className="input" placeholder="Occasions (virgules)" value={newProd.occasions} onChange={(e) => setNewProd({ ...newProd, occasions: e.target.value })} />
            </div>
            <div style={{ display: 'flex', gap: 10, marginTop: 10 }}>
              <input className="input" placeholder="Description" value={newProd.description} onChange={(e) => setNewProd({ ...newProd, description: e.target.value })} />
              <button type="submit" className="btn btn-primary">+ Ajouter</button>
            </div>
          </form>
          <div className="panel table-wrap">
            <table>
              <thead><tr><th>Code</th><th>Nom</th><th>Catégorie</th><th>Prix</th><th>Stock</th><th>Action</th></tr></thead>
              <tbody>
                {produits.map((p) => (
                  <tr key={p.code}>
                    <td><code>{p.code}</code></td><td>{p.nom}</td><td>{p.categorie}</td><td>{p.prix} DH</td><td>{p.stock}</td>
                    <td><button type="button" className="btn btn-danger btn-sm" onClick={() => delProduit(p.code)}>Supprimer</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'categories' && (
        <div className="split-2">
          <form className="panel" onSubmit={addCat} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <h3 style={{ fontSize: 24 }}>Nouvelle catégorie</h3>
            <input className="input" required placeholder="Nom" value={newCat.nom} onChange={(e) => setNewCat({ ...newCat, nom: e.target.value })} />
            <input className="input" placeholder="Description" value={newCat.description} onChange={(e) => setNewCat({ ...newCat, description: e.target.value })} />
            <button className="btn btn-primary" type="submit" style={{ alignSelf: 'flex-start' }}>+ Créer</button>
          </form>
          <div className="panel table-wrap">
            <table>
              <thead><tr><th>Code</th><th>Nom</th><th>Action</th></tr></thead>
              <tbody>
                {categories.map((c) => (
                  <tr key={c.code}>
                    <td><code>{c.code}</code></td><td>{c.nom}</td>
                    <td><button type="button" className="btn btn-danger btn-sm" onClick={() => delCat(c.code)}>Supprimer</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'commandes' && (
        <div className="panel table-wrap">
          <table>
            <thead><tr><th>Code</th><th>Cliente</th><th>Total</th><th>Statut</th></tr></thead>
            <tbody>
              {commandes.map((cmd) => (
                <tr key={cmd.code}>
                  <td><code>{cmd.code}</code></td><td>{cmd.client_code}</td><td><strong>{cmd.total} DH</strong></td>
                  <td>
                    <select className="select" style={{ width: 140 }} value={cmd.statut} onChange={(e) => updateStatutCmd(cmd.code, e.target.value)}>
                      {['En cours', 'Validee', 'Livree', 'Annulee'].map((s) => <option key={s} value={s}>{s}</option>)}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'avis' && (
        <div className="panel table-wrap">
          <table>
            <thead><tr><th>Code</th><th>Produit</th><th>Note</th><th>Commentaire</th><th>Statut</th></tr></thead>
            <tbody>
              {avis.map((av) => (
                <tr key={av.code}>
                  <td><code>{av.code}</code></td><td>{av.produit_code}</td><td>{'★'.repeat(av.note)}</td><td>{av.commentaire}</td>
                  <td>
                    <select className="select" style={{ width: 140 }} value={av.statut} onChange={(e) => moderateAvis(av.code, e.target.value)}>
                      {['Approuve', 'En attente', 'Rejete'].map((s) => <option key={s} value={s}>{s}</option>)}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'assortiments' && (
        <div>
          <form className="panel" onSubmit={addAssort} style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: 10, alignItems: 'end' }}>
            <div className="field">
              <label>Produit A</label>
              <select className="select" value={newAssort.produit_a} onChange={(e) => setNewAssort({ ...newAssort, produit_a: e.target.value })}>
                {produits.map((p) => <option key={p.code} value={p.code}>{p.code} — {p.nom}</option>)}
              </select>
            </div>
            <div className="field">
              <label>Produit B</label>
              <select className="select" value={newAssort.produit_b} onChange={(e) => setNewAssort({ ...newAssort, produit_b: e.target.value })}>
                {produits.map((p) => <option key={p.code} value={p.code}>{p.code} — {p.nom}</option>)}
              </select>
            </div>
            <div className="field">
              <label>Score (0..1)</label>
              <input className="input" type="number" step="0.01" min="0" max="1" value={newAssort.score} onChange={(e) => setNewAssort({ ...newAssort, score: e.target.value })} />
            </div>
            <div className="field">
              <label>Raison</label>
              <input className="input" required placeholder="Harmonie dorée..." value={newAssort.raison} onChange={(e) => setNewAssort({ ...newAssort, raison: e.target.value })} />
            </div>
            <button type="submit" className="btn btn-primary">+ Relier</button>
          </form>
          <div className="panel table-wrap">
            <table>
              <thead><tr><th>Produit A</th><th>Produit B</th><th>Score</th><th>Raison</th><th>Action</th></tr></thead>
              <tbody>
                {assortiments.map((a) => (
                  <tr key={`${a.produit_a}-${a.produit_b}`}>
                    <td>{a.nom_a}</td><td>{a.nom_b}</td><td><strong>{a.score}</strong></td><td>{a.raison}</td>
                    <td><button type="button" className="btn btn-danger btn-sm" onClick={() => delAssort(a.produit_a, a.produit_b)}>Supprimer</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'compare' && <CompareAlgorithmsPanel />}
    </div>
  );
}
