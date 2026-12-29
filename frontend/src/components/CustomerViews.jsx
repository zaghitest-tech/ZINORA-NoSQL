import { useEffect, useState } from 'react';
import { apiFetch } from '../api';
import ProductVisual from './ProductVisual';

const ALL_STYLES = ['Traditionnel', 'Moderne'];
const ALL_COULEURS = ['Dore', 'Vert emeraude', 'Rose poudre', 'Argente', 'Noir'];
const ALL_OCCASIONS = ['Mariage', 'Fiancailles', 'Soiree', 'Ceremonie', 'Quotidien'];
const ALL_MATIERES = ['Acier inoxydable', 'Plaque or', 'Laiton dore', 'Argent 925', 'Cuir et broderie', 'Velours'];

export function ProductCard({ produit, raison, score, isFav, onToggleFav, onAddCart, onOpenDetail }) {
  const style = produit?.caracteristiques?.style || '';
  return (
    <article className="product-card">
      <div className="product-visual-wrap" onClick={() => onOpenDetail(produit.code)}>
        <ProductVisual produit={produit} />
        <button
          type="button"
          className="fav-float"
          title={isFav ? 'Retirer des favoris' : 'Ajouter aux favoris'}
          onClick={(e) => { e.stopPropagation(); onToggleFav(produit.code); }}
        >
          {isFav ? '❤️' : '🤍'}
        </button>
      </div>
      <div className="product-body">
        <div className="product-meta">
          <span>{produit.categorie}</span>
          <span>{style}</span>
        </div>
        <h3 className="product-title" onClick={() => onOpenDetail(produit.code)}>
          {produit.nom}
        </h3>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span className="product-price">{produit.prix} DH</span>
          {score !== undefined && (
            <span className="chip" style={{ background: 'var(--gold-soft)', color: 'var(--gold-dark)', fontWeight: 700 }}>
              Score {score}
            </span>
          )}
        </div>
        {raison && (
          <div className="reason-box">
            <strong>Pourquoi ?</strong> {raison}
          </div>
        )}
        <div className="product-actions">
          <button type="button" className="btn btn-secondary btn-sm" onClick={() => onOpenDetail(produit.code)}>
            Détails
          </button>
          <button
            type="button"
            className="btn btn-primary btn-sm"
            disabled={produit.stock <= 0}
            onClick={() => onAddCart(produit.code)}
          >
            {produit.stock > 0 ? '+ Panier' : 'Rupture'}
          </button>
        </div>
      </div>
    </article>
  );
}

export function HomeView({ produits, favCodes, onToggleFav, onAddCart, onOpenDetail, onNavigate }) {
  const featured = produits.slice(0, 4);
  return (
    <div>
      <section className="hero">
        <div>
          <span className="hero-eyebrow">Maison de Bijoux &amp; IA Graphe</span>
          <h1>L&apos;élégance marocaine guidée par vos goûts.</h1>
          <p>
            Découvrez des bijoux et accessoires pensés pour vos caftans et vos occasions.
            Notre moteur <strong>ZINORA</strong> combine <strong>MongoDB</strong> et <strong>Neo4j</strong> pour
            recommander des pièces assorties et vous expliquer clairement chaque suggestion.
          </p>
          <div className="hero-actions">
            <button type="button" className="btn btn-primary" onClick={() => onNavigate('look')}>
              ✨ Complete My Look
            </button>
            <button type="button" className="btn btn-pink" onClick={() => onNavigate('reco')}>
              💎 Pour Vous
            </button>
            <button type="button" className="btn btn-secondary" onClick={() => onNavigate('catalogue')}>
              Explorer le catalogue
            </button>
          </div>
        </div>
        <div className="hero-showcase">
          {featured.slice(0, 4).map((p) => (
            <div key={p.code} className="hero-mini-card" style={{ cursor: 'pointer' }} onClick={() => onOpenDetail(p.code)}>
              <ProductVisual produit={p} height={92} />
              <div style={{ paddingTop: 8 }}>
                <div style={{ fontFamily: 'Cormorant Garamond, serif', fontSize: 16, fontWeight: 700 }}>{p.nom}</div>
                <div style={{ fontSize: 12.5, color: 'var(--gold-dark)', fontWeight: 700 }}>{p.prix} DH</div>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="pillars">
        <div className="pillar-card">
          <span className="pillar-tag tag-mongo">MongoDB</span>
          <h3 style={{ fontSize: 23, marginBottom: 6 }}>Catalogue flexible</h3>
          <p style={{ margin: 0, fontSize: 13.5, color: 'var(--muted)', lineHeight: 1.55 }}>
            Un bracelet a un diamètre et un fermoir, une pochette a une largeur et une bandoulière :
            MongoDB stocke chaque fiche sans colonnes vides inutiles.
          </p>
        </div>
        <div className="pillar-card">
          <span className="pillar-tag tag-neo4j">Neo4j</span>
          <h3 style={{ fontSize: 23, marginBottom: 6 }}>Recommandations graphe</h3>
          <p style={{ margin: 0, fontSize: 13.5, color: 'var(--muted)', lineHeight: 1.55 }}>
            Traversées multi-sauts, similarité de Jaccard entre clientes et relations
            <code> ASSORTI_A</code> pour composer vos parures de caftan.
          </p>
        </div>
        <div className="pillar-card">
          <span className="pillar-tag tag-pink">Explicable</span>
          <h3 style={{ fontSize: 23, marginBottom: 6 }}>Transparence totale</h3>
          <p style={{ margin: 0, fontSize: 13.5, color: 'var(--muted)', lineHeight: 1.55 }}>
            Chaque produit recommandé affiche la raison exacte : clientes similaires,
            couleurs préférées, style et respect de votre budget.
          </p>
        </div>
      </section>

      <div className="section-header">
        <div>
          <h2>Pièces phares</h2>
          <p>Une sélection issue de notre catalogue MongoDB ({produits.length} créations)</p>
        </div>
        <button type="button" className="btn btn-secondary btn-sm" onClick={() => onNavigate('catalogue')}>
          Voir tout →
        </button>
      </div>
      <div className="grid-products">
        {produits.slice(0, 8).map((p) => (
          <ProductCard
            key={p.code}
            produit={p}
            isFav={favCodes.has(p.code)}
            onToggleFav={onToggleFav}
            onAddCart={onAddCart}
            onOpenDetail={onOpenDetail}
          />
        ))}
      </div>
    </div>
  );
}

export function CatalogueView({ categories, favCodes, onToggleFav, onAddCart, onOpenDetail }) {
  const [filters, setFilters] = useState({ q: '', categorie: '', couleur: '', style: '', occasion: '', prix_max: '' });
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  async function load(activeFilters = filters) {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      Object.entries(activeFilters).forEach(([k, v]) => {
        if (v !== '' && v !== null) params.append(k, v);
      });
      const qs = params.toString();
      const data = await apiFetch(`/api/produits${qs ? `?${qs}` : ''}`);
      setItems(data);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(filters); }, []);

  function reset() {
    const empty = { q: '', categorie: '', couleur: '', style: '', occasion: '', prix_max: '' };
    setFilters(empty);
    load(empty);
  }

  return (
    <div>
      <div className="section-header">
        <div>
          <h2>Catalogue ZINORA</h2>
          <p>Recherche et filtrage en direct sur MongoDB (index composé catégorie + couleur + prix)</p>
        </div>
        <span className="chip">{items.length} produit(s)</span>
      </div>

      <form
        className="panel filters-bar"
        onSubmit={(e) => { e.preventDefault(); load(filters); }}
      >
        <div className="field">
          <label>Recherche</label>
          <input
            className="input"
            placeholder="Collier, émeraude, mdamma..."
            value={filters.q}
            onChange={(e) => setFilters({ ...filters, q: e.target.value })}
          />
        </div>
        <div className="field">
          <label>Catégorie</label>
          <select className="select" value={filters.categorie} onChange={(e) => setFilters({ ...filters, categorie: e.target.value })}>
            <option value="">Toutes</option>
            {categories.map((c) => <option key={c.code} value={c.nom}>{c.nom}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Couleur</label>
          <select className="select" value={filters.couleur} onChange={(e) => setFilters({ ...filters, couleur: e.target.value })}>
            <option value="">Toutes</option>
            {ALL_COULEURS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Style</label>
          <select className="select" value={filters.style} onChange={(e) => setFilters({ ...filters, style: e.target.value })}>
            <option value="">Tous</option>
            {ALL_STYLES.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Occasion</label>
          <select className="select" value={filters.occasion} onChange={(e) => setFilters({ ...filters, occasion: e.target.value })}>
            <option value="">Toutes</option>
            {ALL_OCCASIONS.map((o) => <option key={o} value={o}>{o}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Prix max</label>
          <input
            className="input"
            type="number"
            min="0"
            placeholder="500"
            value={filters.prix_max}
            onChange={(e) => setFilters({ ...filters, prix_max: e.target.value })}
          />
        </div>
        <div style={{ display: 'flex', gap: 6 }}>
          <button type="submit" className="btn btn-primary btn-sm">Filtrer</button>
          <button type="button" className="btn btn-secondary btn-sm" onClick={reset}>Réinit.</button>
        </div>
      </form>

      {loading ? (
        <p style={{ color: 'var(--muted)' }}>Chargement du catalogue...</p>
      ) : items.length === 0 ? (
        <div className="panel">Aucun produit ne correspond à ces critères.</div>
      ) : (
        <div className="grid-products">
          {items.map((p) => (
            <ProductCard
              key={p.code}
              produit={p}
              isFav={favCodes.has(p.code)}
              onToggleFav={onToggleFav}
              onAddCart={onAddCart}
              onOpenDetail={onOpenDetail}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export function RecommendationsView({ user, favCodes, onToggleFav, onAddCart, onOpenDetail }) {
  const defaultCode = user?.role === 'cliente' ? user.code : 'CLI-001';
  const [selectedClient, setSelectedClient] = useState(defaultCode);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    apiFetch(`/api/recommendations/client/${selectedClient}?k=4`)
      .then((res) => { if (active) setData(res); })
      .catch((err) => { if (active) { setData(null); setError(err.message); } })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [selectedClient]);

  const demoClients = [
    { code: 'CLI-001', label: 'Salma (CLI-001 — historique actif)' },
    { code: 'CLI-002', label: 'Douaa (CLI-002 — historique actif)' },
    { code: 'CLI-005', label: 'Kenza (CLI-005 — style moderne)' },
    { code: 'CLI-010', label: 'Aya (CLI-010 — Cold Start, 0 achat !)' },
  ];

  return (
    <div>
      <div className="section-header">
        <div>
          <h2>Recommandations Pour Vous</h2>
          <p>Comparaison en direct : <strong>Filtrage collaboratif (Neo4j)</strong> vs <strong>Filtrage par contenu (Cosinus)</strong></p>
        </div>
        <div style={{ minWidth: 270 }}>
          <select className="select" value={selectedClient} onChange={(e) => setSelectedClient(e.target.value)}>
            {user?.role === 'cliente' && !demoClients.some((c) => c.code === user.code) && (
              <option value={user.code}>{user.prenom} ({user.code} — mon compte)</option>
            )}
            {demoClients.map((c) => <option key={c.code} value={c.code}>{c.label}</option>)}
          </select>
        </div>
      </div>

      {loading ? (
        <div className="panel">Calcul des recommandations en cours...</div>
      ) : error || !data ? (
        <div className="alert alert-warn">
          Impossible de charger les recommandations : {error || 'Vérifiez que FastAPI et TP2-Neo4j sont démarrés.'}
        </div>
      ) : (
        <div className="split-2">
          <div className="panel">
            <span className="pillar-tag tag-neo4j">Neo4j · Jaccard</span>
            <h3 style={{ fontSize: 27, marginBottom: 4 }}>Filtrage collaboratif</h3>
            <p style={{ fontSize: 13, color: 'var(--muted)', marginTop: 0 }}>
              Basé sur les achats des clientes similaires · Temps : <strong>{data.collaboratif.execution_time_ms} ms</strong>
            </p>
            {data.collaboratif.clientes_similaires?.length > 0 && (
              <div className="chips" style={{ marginBottom: 14 }}>
                {data.collaboratif.clientes_similaires.slice(0, 4).map((s) => (
                  <span key={s.code} className="chip">{s.prenom} (Jaccard {s.jaccard})</span>
                ))}
              </div>
            )}
            {data.collaboratif.note && <div className="alert alert-warn">{data.collaboratif.note}</div>}
            <div className="grid-products" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))' }}>
              {data.collaboratif.recommendations.map((item) => (
                <ProductCard
                  key={item.produit.code}
                  produit={item.produit}
                  score={item.score}
                  raison={item.explication}
                  isFav={favCodes.has(item.produit.code)}
                  onToggleFav={onToggleFav}
                  onAddCart={onAddCart}
                  onOpenDetail={onOpenDetail}
                />
              ))}
            </div>
          </div>

          <div className="panel">
            <span className="pillar-tag tag-pink">Contenu · Cosinus</span>
            <h3 style={{ fontSize: 27, marginBottom: 4 }}>Filtrage basé sur le contenu</h3>
            <p style={{ fontSize: 13, color: 'var(--muted)', marginTop: 0 }}>
              Basé sur vos préférences et attributs produits · Temps : <strong>{data.contenu.execution_time_ms} ms</strong>
            </p>
            {data.contenu.note && <div className="alert alert-info">{data.contenu.note}</div>}
            <div className="grid-products" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))' }}>
              {data.contenu.recommendations.map((item) => (
                <ProductCard
                  key={item.produit.code}
                  produit={item.produit}
                  score={item.score}
                  raison={item.explication}
                  isFav={favCodes.has(item.produit.code)}
                  onToggleFav={onToggleFav}
                  onAddCart={onAddCart}
                  onOpenDetail={onOpenDetail}
                />
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export function CompleteLookView({ favCodes, onToggleFav, onAddCart, onOpenDetail }) {
  const [form, setForm] = useState({
    occasion: 'Mariage',
    couleur: 'Vert emeraude',
    style: 'Traditionnel',
    budget_max: 500,
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  async function generate(e) {
    if (e) e.preventDefault();
    setLoading(true);
    try {
      const res = await apiFetch('/api/recommendations/complete-look', {
        method: 'POST',
        body: JSON.stringify({ ...form, budget_max: Number(form.budget_max) }),
      });
      setResult(res);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { generate(); }, []);

  return (
    <div>
      <div className="section-header">
        <div>
          <h2>Complete My Look</h2>
          <p>Composez une parure marocaine harmonieuse grâce aux relations <code>ASSORTI_A</code> dans Neo4j</p>
        </div>
      </div>

      <form className="panel" onSubmit={generate} style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: 14, alignItems: 'end' }}>
        <div className="field">
          <label>Occasion</label>
          <select className="select" value={form.occasion} onChange={(e) => setForm({ ...form, occasion: e.target.value })}>
            {ALL_OCCASIONS.map((o) => <option key={o} value={o}>{o}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Couleur du caftan / tenue</label>
          <select className="select" value={form.couleur} onChange={(e) => setForm({ ...form, couleur: e.target.value })}>
            {ALL_COULEURS.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Style préféré</label>
          <select className="select" value={form.style} onChange={(e) => setForm({ ...form, style: e.target.value })}>
            {ALL_STYLES.map((s) => <option key={s} value={s}>{s}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Budget maximum (DH)</label>
          <input
            className="input"
            type="number"
            min="100"
            step="50"
            value={form.budget_max}
            onChange={(e) => setForm({ ...form, budget_max: e.target.value })}
          />
        </div>
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Recherche...' : '✨ Composer mon look'}
        </button>
      </form>

      {result && (
        <div>
          <div className="kpi-grid">
            <div className="kpi-card">
              <div className="kpi-label">Pièces sélectionnées</div>
              <div className="kpi-value">{result.look.length}</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Total du look</div>
              <div className="kpi-value" style={{ color: 'var(--gold-dark)' }}>{result.total} DH</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Budget restant</div>
              <div className="kpi-value" style={{ color: 'var(--emerald)' }}>{result.budget_restant} DH</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Temps Neo4j</div>
              <div className="kpi-value" style={{ fontSize: 26 }}>{result.execution_time_ms} ms</div>
            </div>
          </div>

          {result.note ? (
            <div className="alert alert-warn">{result.note}</div>
          ) : (
            <div className="grid-products">
              {result.look.map((entry) => (
                <ProductCard
                  key={entry.produit.code}
                  produit={entry.produit}
                  score={entry.score_assortiment}
                  raison={`${entry.role} — ${entry.explication}`}
                  isFav={favCodes.has(entry.produit.code)}
                  onToggleFav={onToggleFav}
                  onAddCart={onAddCart}
                  onOpenDetail={onOpenDetail}
                />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export function ProductDetailModal({ code, user, isFav, onClose, onToggleFav, onAddCart, onOpenDetail, onGoToCart, notify }) {
  const [detail, setDetail] = useState(null);
  const [note, setNote] = useState(5);
  const [commentaire, setCommentaire] = useState('');
  const [justAdded, setJustAdded] = useState(false);

  async function load() {
    const res = await apiFetch(`/api/produits/${code}`);
    setDetail(res);
  }

  useEffect(() => {
    setJustAdded(false);
    load().catch((err) => notify(err.message, true));
  }, [code]);

  async function handleModalAddCart() {
    const ok = await onAddCart(detail.produit.code);
    if (ok) {
      setJustAdded(true);
    }
  }

  async function submitAvis(e) {
    e.preventDefault();
    try {
      await apiFetch('/api/avis', {
        method: 'POST',
        body: JSON.stringify({ produit_code: code, note: Number(note), commentaire }),
      });
      setCommentaire('');
      notify('Merci ! Votre avis a été ajouté (et synchronisé dans Neo4j si note ≥ 4).');
      load();
    } catch (err) {
      notify(err.message, true);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <button className="modal-close" onClick={onClose}>✕</button>
        {!detail ? (
          <p>Chargement...</p>
        ) : (
          <div>
            <div className="split-2">
              <div style={{ borderRadius: 16, overflow: 'hidden', border: '1px solid var(--border)' }}>
                <ProductVisual produit={detail.produit} height={270} />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                <span className="pillar-tag tag-gold" style={{ alignSelf: 'flex-start' }}>{detail.produit.categorie}</span>
                <h2 style={{ fontSize: 34, margin: 0 }}>{detail.produit.nom}</h2>
                <div style={{ fontSize: 22, fontWeight: 700, color: 'var(--gold-dark)' }}>
                  {detail.produit.prix} DH
                </div>
                <p style={{ color: 'var(--muted)', fontSize: 14, margin: '4px 0' }}>{detail.produit.description}</p>
                <div style={{ fontSize: 13 }}>
                  <strong>Stock disponible :</strong> {detail.produit.stock} unité(s)
                </div>

                <div style={{ background: 'var(--bg)', border: '1px solid var(--border)', borderRadius: 12, padding: 12 }}>
                  <div style={{ fontSize: 11.5, fontWeight: 700, color: 'var(--emerald)', textTransform: 'uppercase', marginBottom: 6 }}>
                    Attributs variables (MongoDB)
                  </div>
                  <div className="chips">
                    {Object.entries(detail.produit.caracteristiques || {}).map(([k, v]) => (
                      <span key={k} className="chip"><strong>{k}:</strong> {String(v)}</span>
                    ))}
                  </div>
                </div>

                <div className="chips">
                  {(detail.produit.occasions || []).map((o) => (
                    <span key={o} className="chip" style={{ background: 'var(--pink-soft)', color: '#7c4d57' }}>{o}</span>
                  ))}
                </div>

                <div style={{ display: 'flex', gap: 10, marginTop: 6, flexWrap: 'wrap' }}>
                  <button
                    type="button"
                    className="btn btn-primary"
                    style={justAdded ? { background: 'var(--emerald)', boxShadow: '0 6px 18px rgba(45,106,79,0.28)' } : undefined}
                    disabled={detail.produit.stock <= 0}
                    onClick={handleModalAddCart}
                  >
                    {justAdded ? '✓ Ajouté au panier !' : '+ Ajouter au panier'}
                  </button>
                  <button type="button" className="btn btn-secondary" onClick={() => onToggleFav(detail.produit.code)}>
                    {isFav ? '❤️ Favori' : '🤍 Favori'}
                  </button>
                </div>
                {justAdded && (
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: 10,
                      background: 'var(--emerald-soft)',
                      color: 'var(--emerald)',
                      border: '1px solid rgba(45,106,79,0.3)',
                      borderRadius: 12,
                      padding: '10px 14px',
                      fontSize: 13.5,
                      fontWeight: 600,
                    }}
                  >
                    <span>✓ Ce produit est bien dans votre panier.</span>
                    <button
                      type="button"
                      className="btn btn-sm"
                      style={{ background: 'var(--emerald)', color: '#fff' }}
                      onClick={() => { onClose(); onGoToCart(); }}
                    >
                      Voir mon panier →
                    </button>
                  </div>
                )}
              </div>
            </div>

            {detail.assortis.length > 0 && (
              <div style={{ marginTop: 26 }}>
                <span className="pillar-tag tag-neo4j">Neo4j · ASSORTI_A</span>
                <h3 style={{ fontSize: 24, marginBottom: 10 }}>Souvent assorti avec</h3>
                <div className="grid-products" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(190px, 1fr))' }}>
                  {detail.assortis.map((p) => (
                    <div key={p.code} className="product-card" style={{ cursor: 'pointer' }} onClick={() => onOpenDetail(p.code)}>
                      <ProductVisual produit={p} height={110} />
                      <div className="product-body" style={{ padding: 10 }}>
                        <strong style={{ fontFamily: 'Cormorant Garamond, serif', fontSize: 17 }}>{p.nom}</strong>
                        <span style={{ color: 'var(--gold-dark)', fontWeight: 700, fontSize: 13 }}>{p.prix} DH</span>
                        <span style={{ fontSize: 11.5, color: 'var(--muted)' }}>{p.raison_assortiment}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            <div style={{ marginTop: 26 }}>
              <h3 style={{ fontSize: 24, marginBottom: 10 }}>Avis clients ({detail.avis.length})</h3>
              {detail.avis.map((av) => (
                <div key={av.code} style={{ borderBottom: '1px solid var(--beige)', padding: '10px 0' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 13 }}>
                    <strong>{av.client_code}</strong>
                    <span style={{ color: 'var(--gold-dark)' }}>{'★'.repeat(av.note)}{'☆'.repeat(5 - av.note)}</span>
                  </div>
                  <p style={{ margin: '4px 0 0', fontSize: 13.5, color: 'var(--muted)' }}>{av.commentaire}</p>
                </div>
              ))}
              {user && (
                <form onSubmit={submitAvis} style={{ marginTop: 14, display: 'flex', flexDirection: 'column', gap: 8 }}>
                  <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
                    <label style={{ fontSize: 13, fontWeight: 600 }}>Votre note :</label>
                    <select className="select" style={{ width: 100 }} value={note} onChange={(e) => setNote(e.target.value)}>
                      {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n} / 5</option>)}
                    </select>
                  </div>
                  <textarea
                    className="textarea"
                    required
                    placeholder="Partagez votre avis sur cette création..."
                    value={commentaire}
                    onChange={(e) => setCommentaire(e.target.value)}
                  />
                  <button className="btn btn-secondary btn-sm" type="submit" style={{ alignSelf: 'flex-start' }}>
                    Publier mon avis
                  </button>
                </form>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export function CartAndOrdersView({ user, panier, commandes, onRemoveCart, onCheckout, onOpenAuth }) {
  if (!user) {
    return (
      <div className="panel" style={{ textAlign: 'center', padding: 40 }}>
        <h2>Votre panier &amp; commandes</h2>
        <p style={{ color: 'var(--muted)' }}>Connectez-vous pour gérer votre panier et passer une commande.</p>
        <button type="button" className="btn btn-primary" onClick={onOpenAuth}>Se connecter</button>
      </div>
    );
  }
  return (
    <div className="split-2">
      <div className="panel">
        <h2 style={{ fontSize: 30 }}>Mon panier</h2>
        {!panier?.articles?.length ? (
          <p style={{ color: 'var(--muted)' }}>Votre panier est vide.</p>
        ) : (
          <div>
            {panier.articles.map((art) => (
              <div key={art.produit_code} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '12px 0', borderBottom: '1px solid var(--beige)' }}>
                <div>
                  <strong>{art.nom}</strong>
                  <div style={{ fontSize: 12.5, color: 'var(--muted)' }}>
                    {art.quantite} × {art.prix_unitaire} DH
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <strong style={{ color: 'var(--gold-dark)' }}>{art.sous_total} DH</strong>
                  <button type="button" className="btn btn-danger btn-sm" onClick={() => onRemoveCart(art.produit_code)}>
                    Retirer
                  </button>
                </div>
              </div>
            ))}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 18 }}>
              <span style={{ fontSize: 16, fontWeight: 700 }}>Total :</span>
              <span style={{ fontSize: 22, fontWeight: 700, color: 'var(--gold-dark)' }}>{panier.total} DH</span>
            </div>
            <button type="button" className="btn btn-primary" style={{ width: '100%', marginTop: 16 }} onClick={onCheckout}>
              Confirmer la commande (MongoDB + sync Neo4j)
            </button>
          </div>
        )}
      </div>

      <div className="panel">
        <h2 style={{ fontSize: 30 }}>Historique des commandes</h2>
        {!commandes.length ? (
          <p style={{ color: 'var(--muted)' }}>Aucune commande pour le moment.</p>
        ) : (
          commandes.map((cmd) => (
            <div key={cmd.code} style={{ border: '1px solid var(--border)', borderRadius: 12, padding: 14, marginBottom: 12, background: 'var(--bg)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                <strong>{cmd.code}</strong>
                <span className="chip" style={{ background: 'var(--gold-soft)', color: 'var(--gold-dark)' }}>{cmd.statut}</span>
              </div>
              <div style={{ fontSize: 12.5, color: 'var(--muted)', marginBottom: 8 }}>
                {new Date(cmd.date_commande).toLocaleDateString('fr-FR')}
              </div>
              {cmd.lignes.map((l, idx) => (
                <div key={idx} style={{ fontSize: 13, display: 'flex', justifyContent: 'space-between' }}>
                  <span>{l.quantite} × {l.nom_produit}</span>
                  <span>{l.quantite * l.prix_unitaire} DH</span>
                </div>
              ))}
              <div style={{ borderTop: '1px solid var(--border)', marginTop: 8, paddingTop: 6, textAlign: 'right', fontWeight: 700 }}>
                Total : {cmd.total} DH
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export function ProfileView({ user, favoris, favCodes, onToggleFav, onAddCart, onOpenDetail, onUserUpdated, onOpenAuth, notify }) {
  const [prefs, setPrefs] = useState({
    styles: user?.preferences?.styles || [],
    couleurs: user?.preferences?.couleurs || [],
    matieres: user?.preferences?.matieres || [],
    budget_max: user?.preferences?.budget_max || 500,
  });

  useEffect(() => {
    if (user?.preferences) {
      setPrefs({
        styles: user.preferences.styles || [],
        couleurs: user.preferences.couleurs || [],
        matieres: user.preferences.matieres || [],
        budget_max: user.preferences.budget_max || 500,
      });
    }
  }, [user]);

  if (!user) {
    return (
      <div className="panel" style={{ textAlign: 'center', padding: 40 }}>
        <h2>Mon profil &amp; préférences</h2>
        <p style={{ color: 'var(--muted)' }}>Connectez-vous pour personnaliser vos goûts et voir vos favoris.</p>
        <button type="button" className="btn btn-primary" onClick={onOpenAuth}>Se connecter</button>
      </div>
    );
  }

  function toggle(key, val) {
    setPrefs((prev) => ({
      ...prev,
      [key]: prev[key].includes(val) ? prev[key].filter((x) => x !== val) : [...prev[key], val],
    }));
  }

  async function savePrefs(e) {
    e.preventDefault();
    try {
      const updated = await apiFetch('/api/auth/preferences', {
        method: 'PUT',
        body: JSON.stringify({ ...prefs, budget_max: Number(prefs.budget_max) }),
      });
      onUserUpdated(updated);
      notify('Préférences enregistrées dans MongoDB et synchronisées dans Neo4j !');
    } catch (err) {
      notify(err.message, true);
    }
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 22 }}>
      <div className="panel">
        <span className="pillar-tag tag-pink">Profil {user.code}</span>
        <h2 style={{ fontSize: 30, marginBottom: 4 }}>{user.prenom} {user.nom}</h2>
        <p style={{ marginTop: 0, color: 'var(--muted)', fontSize: 13.5 }}>{user.email} · {user.ville}</p>

        <form onSubmit={savePrefs} style={{ display: 'flex', flexDirection: 'column', gap: 16, marginTop: 14 }}>
          <div>
            <div style={{ fontSize: 12.5, fontWeight: 700, marginBottom: 6 }}>Styles préférés</div>
            <div className="chips">
              {ALL_STYLES.map((s) => (
                <button key={s} type="button" className={`chip chip-toggle ${prefs.styles.includes(s) ? 'selected' : ''}`} onClick={() => toggle('styles', s)}>{s}</button>
              ))}
            </div>
          </div>
          <div>
            <div style={{ fontSize: 12.5, fontWeight: 700, marginBottom: 6 }}>Couleurs préférées</div>
            <div className="chips">
              {ALL_COULEURS.map((c) => (
                <button key={c} type="button" className={`chip chip-toggle ${prefs.couleurs.includes(c) ? 'selected' : ''}`} onClick={() => toggle('couleurs', c)}>{c}</button>
              ))}
            </div>
          </div>
          <div>
            <div style={{ fontSize: 12.5, fontWeight: 700, marginBottom: 6 }}>Matières préférées</div>
            <div className="chips">
              {ALL_MATIERES.map((m) => (
                <button key={m} type="button" className={`chip chip-toggle ${prefs.matieres.includes(m) ? 'selected' : ''}`} onClick={() => toggle('matieres', m)}>{m}</button>
              ))}
            </div>
          </div>
          <div className="field" style={{ maxWidth: 220 }}>
            <label>Budget maximum (DH)</label>
            <input className="input" type="number" min="0" value={prefs.budget_max} onChange={(e) => setPrefs({ ...prefs, budget_max: e.target.value })} />
          </div>
          <button type="submit" className="btn btn-primary" style={{ alignSelf: 'flex-start' }}>
            Enregistrer mes préférences
          </button>
        </form>
      </div>

      <div>
        <div className="section-header">
          <div>
            <h2>Mes favoris ({favoris.length})</h2>
            <p>Synchronisés avec la relation <code>AIME</code> dans Neo4j</p>
          </div>
        </div>
        {favoris.length === 0 ? (
          <div className="panel">Aucun produit en favori.</div>
        ) : (
          <div className="grid-products">
            {favoris.map((p) => (
              <ProductCard
                key={p.code}
                produit={p}
                isFav={favCodes.has(p.code)}
                onToggleFav={onToggleFav}
                onAddCart={onAddCart}
                onOpenDetail={onOpenDetail}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
