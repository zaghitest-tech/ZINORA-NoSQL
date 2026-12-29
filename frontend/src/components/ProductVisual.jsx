import { useEffect, useState } from 'react';

const COLOR_THEME = {
  Dore: { bg: '#f7f0e0', accent: '#c8a45d', deep: '#96712d' },
  'Vert emeraude': { bg: '#e6f2ec', accent: '#2d6a4f', deep: '#1b4332' },
  'Rose poudre': { bg: '#f5e6e8', accent: '#c28b96', deep: '#8d5b66' },
  Argente: { bg: '#eff1f4', accent: '#8e9aa8', deep: '#5c6672' },
  Noir: { bg: '#ebe7e4', accent: '#3d3531', deep: '#1e1917' },
};

function CategoryIcon({ categorie, accent, deep }) {
  if (categorie === 'Bracelet') {
    return (
      <g>
        <ellipse cx="100" cy="82" rx="44" ry="30" fill="none" stroke={accent} strokeWidth="9" />
        <ellipse cx="100" cy="82" rx="44" ry="30" fill="none" stroke={deep} strokeWidth="1.5" strokeDasharray="4 4" />
        <circle cx="100" cy="52" r="7" fill={deep} />
        <circle cx="100" cy="52" r="3" fill="#fff" />
      </g>
    );
  }
  if (categorie === 'Collier') {
    return (
      <g>
        <path d="M52 44 Q100 116 148 44" fill="none" stroke={accent} strokeWidth="5" strokeLinecap="round" />
        <circle cx="100" cy="88" r="10" fill={accent} stroke={deep} strokeWidth="2" />
        <path d="M100 98 L108 112 L100 122 L92 112 Z" fill={deep} />
        <circle cx="100" cy="88" r="3.5" fill="#fff" />
      </g>
    );
  }
  if (categorie === 'Bague') {
    return (
      <g>
        <circle cx="100" cy="90" r="28" fill="none" stroke={accent} strokeWidth="8" />
        <path d="M88 58 L100 44 L112 58 L100 68 Z" fill={deep} />
        <path d="M92 56 L100 48 L108 56 L100 62 Z" fill="#fff" opacity="0.6" />
      </g>
    );
  }
  if (categorie === "Boucles d'oreilles") {
    return (
      <g>
        <path d="M74 42 Q74 30 80 30 Q84 30 84 40" fill="none" stroke={deep} strokeWidth="2.5" />
        <circle cx="79" cy="52" r="6" fill={accent} />
        <path d="M79 62 L90 88 L79 112 L68 88 Z" fill={accent} stroke={deep} strokeWidth="2" />
        <path d="M116 42 Q116 30 122 30 Q126 30 126 40" fill="none" stroke={deep} strokeWidth="2.5" />
        <circle cx="121" cy="52" r="6" fill={accent} />
        <path d="M121 62 L132 88 L121 112 L110 88 Z" fill={accent} stroke={deep} strokeWidth="2" />
      </g>
    );
  }
  if (categorie === 'Ceinture caftan') {
    return (
      <g>
        <rect x="30" y="70" width="140" height="22" rx="11" fill={accent} />
        <rect x="82" y="60" width="36" height="42" rx="10" fill={deep} />
        <circle cx="100" cy="81" r="9" fill="#fff" opacity="0.85" />
        <circle cx="100" cy="81" r="4" fill={accent} />
      </g>
    );
  }
  return (
    <g>
      <path d="M74 62 Q100 30 126 62" fill="none" stroke={deep} strokeWidth="4" />
      <rect x="56" y="60" width="88" height="58" rx="12" fill={accent} />
      <path d="M56 76 L100 94 L144 76" fill="none" stroke={deep} strokeWidth="2.5" />
      <circle cx="100" cy="94" r="5" fill="#fff" />
    </g>
  );
}

export default function ProductVisual({ produit, height = 195 }) {
  const couleur = produit?.caracteristiques?.couleur || 'Dore';
  const theme = COLOR_THEME[couleur] || COLOR_THEME.Dore;
  const imgUrl = produit?.image_url || '';
  const [imgFailed, setImgFailed] = useState(false);

  useEffect(() => {
    setImgFailed(false);
  }, [imgUrl]);

  return (
    <div
      style={{
        height,
        background: `radial-gradient(circle at 30% 25%, #ffffff 0%, ${theme.bg} 78%)`,
        display: 'grid',
        placeItems: 'center',
        borderBottom: '1px solid #e5d9c8',
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {imgUrl && !imgFailed ? (
        <img
          src={imgUrl}
          alt={produit?.nom || 'Bijou ZINORA'}
          onError={() => setImgFailed(true)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: 'center',
            display: 'block',
          }}
        />
      ) : (
        <svg viewBox="0 0 200 150" width="100%" height="100%" aria-label={produit?.nom}>
          <circle cx="100" cy="78" r="54" fill="#fff" opacity="0.45" />
          <CategoryIcon categorie={produit?.categorie} accent={theme.accent} deep={theme.deep} />
        </svg>
      )}
      <span
        style={{
          position: 'absolute',
          bottom: 8,
          left: 10,
          fontSize: 10.5,
          fontWeight: 700,
          color: theme.deep,
          background: 'rgba(255,255,255,0.9)',
          padding: '3px 8px',
          borderRadius: 999,
          border: `1px solid ${theme.accent}55`,
          backdropFilter: 'blur(4px)',
        }}
      >
        {couleur}
      </span>
    </div>
  );
}
