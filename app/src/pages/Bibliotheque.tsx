import { useState } from 'react'
import { Library } from 'lucide-react'
import { Vide } from '../ui'

const RAYONS = [
  { cle: 'en_cours', label: 'En cours' },
  { cle: 'a_lire', label: 'À lire' },
  { cle: 'lu', label: 'Lus' },
] as const

export function Bibliotheque() {
  const [rayon, setRayon] = useState<(typeof RAYONS)[number]['cle']>('en_cours')
  return (
    <div className="flex flex-col gap-5">
      <h1 className="titre">Bibliothèque</h1>
      <div className="flex gap-1 rounded-full bg-surface-2 p-1" role="tablist">
        {RAYONS.map(({ cle, label }) => (
          <button
            key={cle}
            type="button"
            role="tab"
            aria-selected={rayon === cle}
            onClick={() => setRayon(cle)}
            className={`h-9 flex-1 rounded-full text-sm font-medium transition ${rayon === cle ? 'bg-surface text-fg shadow-sm' : 'text-muted'}`}
          >
            {label}
          </button>
        ))}
      </div>
      <Vide
        icone={<Library className="size-6" strokeWidth={1.7} />}
        titre="Aucun livre ici"
        texte="Les livres ajoutés depuis « Chercher » se rangeront ici, en couvertures."
      />
    </div>
  )
}
