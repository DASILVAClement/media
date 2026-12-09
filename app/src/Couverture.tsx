import { useState } from 'react'

// Couverture dessinée de la collection (docs/CHARTE.md) : un aplat, une forme géométrique d'une autre couleur, le titre
// en Archivo étroit. Couleur et forme sont tirées de l'identifiant, pour qu'un livre garde toujours la même.

const PALETTE = ['#ff4f12', '#2347ff', '#111111', '#ffd23f', '#ff9ec4', '#0f9d8a']
const SOMBRES = new Set(['#2347ff', '#111111', '#0f9d8a'])

// Espace insécable avant ! ? : ; pour que la ponctuation ne tombe pas seule à la ligne.
export const typo = (texte: string) => texte.replace(/ ([!?:;»])/g, '\u00a0$1')

type Props = { id: number; titre: string; auteur: string; image?: boolean; src?: string }

/** La vraie couverture si un registre en a une (core/registre.py), sinon celle de la collection. */
export function Couverture({ image, src, ...livre }: Props) {
  const [echec, setEchec] = useState(false)
  if ((image || src) && !echec) {
    return (
      <img
        src={src ?? `/api/livres/${livre.id}/couverture`}
        alt=""
        loading="lazy"
        onError={() => setEchec(true)}
        className="aspect-[2/3] w-full rounded-[2px] bg-surface-2 object-cover shadow-[0_1px_1px_rgba(0,0,0,.2),0_4px_10px_-4px_rgba(0,0,0,.35)]"
      />
    )
  }
  return <CouvertureDessinee {...livre} />
}

/** Un nombre stable tiré d'un texte : donne sa couverture dessinée à un résultat de recherche, qui n'a pas d'id. */
export function empreinte(texte: string) {
  let n = 0
  for (const c of texte) n = (n * 31 + c.charCodeAt(0)) >>> 0
  return n
}

function CouvertureDessinee({ id, titre, auteur }: Omit<Props, 'image' | 'src'>) {
  const fond = PALETTE[id % PALETTE.length]
  const forme = PALETTE[(id + 2) % PALETTE.length]
  const encre = SOMBRES.has(fond) ? '#ffffff' : '#111111'
  // La taille suit le mot le plus long, pour qu'aucun ne soit coupé ; en cqw, elle suit la largeur de la couverture.
  const motLePlusLong = Math.max(...titre.split(/[\s-]+/).map((m) => m.length))
  const taille = Math.min(17, 92 / (motLePlusLong * 0.5))
  const variante = id % 3
  return (
    <div
      className="relative aspect-[2/3] w-full overflow-hidden rounded-[2px] shadow-[0_1px_1px_rgba(0,0,0,.2),0_4px_10px_-4px_rgba(0,0,0,.35)]"
      style={{ background: fond, containerType: 'inline-size' }}
      aria-hidden="true"
    >
      {variante === 0 && (
        <div className="absolute inset-x-0 top-[18%] h-[30%]" style={{ background: forme, clipPath: 'polygon(0 0,100% 30%,100% 100%,0 70%)' }} />
      )}
      {variante === 1 && <div className="absolute -top-[22%] -right-[30%] aspect-square w-[85%] rounded-full" style={{ background: forme }} />}
      {variante === 2 && <div className="absolute -top-[14%] -left-[28%] aspect-square w-[80%] rounded-full" style={{ background: forme }} />}
      <div className="absolute inset-x-[8%] bottom-[6%]" style={{ color: encre }}>
        <p
          className="line-clamp-4 font-extrabold break-words"
          style={{ fontSize: `${taille}cqw`, lineHeight: 0.95, fontStretch: '75%', letterSpacing: '-0.01em' }}
        >
          {typo(titre)}
        </p>
        {auteur && (
          <p className="mt-[4cqw] line-clamp-2 font-medium" style={{ fontSize: '7.5cqw', lineHeight: 1.1 }}>
            {auteur}
          </p>
        )}
      </div>
    </div>
  )
}
