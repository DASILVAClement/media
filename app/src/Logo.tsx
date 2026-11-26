// Même dessin que `public/icone.svg`, tracé en ligne pour qu'il s'affiche avant tout chargement réseau.
export function Logo({ taille = 40 }: { taille?: number }) {
  return (
    <svg
      viewBox="0 0 100 100"
      width={taille}
      height={taille}
      aria-hidden="true"
      style={{ borderRadius: taille * 0.27, flex: 'none', display: 'block' }}
    >
      <rect width="100" height="100" fill="#16213a" />
      <circle cx="50" cy="50" r="29" fill="none" stroke="#ffffff" strokeOpacity=".3" strokeWidth="7" />
      <circle cx="50" cy="50" r="29" fill="none" stroke="#e8574b" strokeWidth="7" strokeLinecap="round" strokeDasharray="118 182.2" transform="rotate(-90 50 50)" />
      <path d="M44 37.5L64 50L44 62.5Z" fill="#ffffff" stroke="#ffffff" strokeWidth="6" strokeLinejoin="round" />
    </svg>
  )
}
