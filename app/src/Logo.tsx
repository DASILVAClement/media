// Même dessin que `public/icone.svg`, tracé en ligne pour qu'il s'affiche avant tout chargement réseau.
export function Logo({ taille = 40 }: { taille?: number }) {
  return (
    <svg
      viewBox="0 0 100 100"
      width={taille}
      height={taille}
      aria-hidden="true"
      style={{ borderRadius: taille * 0.22, flex: 'none', display: 'block' }}
    >
      <rect width="100" height="100" fill="#ff4f12" />
      <rect x="24" y="30" width="14" height="46" fill="#111111" />
      <rect x="41" y="20" width="14" height="56" fill="#111111" />
      <rect x="62" y="34" width="14" height="42" fill="#ffffff" transform="rotate(-9.6 62 76)" />
      <rect x="18" y="76" width="64" height="5" fill="#111111" />
    </svg>
  )
}
