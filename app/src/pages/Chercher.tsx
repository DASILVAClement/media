import { Search } from 'lucide-react'
import { Vide } from '../ui'

export function Chercher() {
  return (
    <div className="flex flex-col gap-5">
      <h1 className="titre">Chercher</h1>
      <label className="flex h-12 items-center gap-2.5 rounded-xl border border-line bg-surface px-3.5 text-muted">
        <Search className="size-5 flex-none" strokeWidth={1.7} />
        <input type="search" disabled placeholder="Un titre, un auteur…" className="min-w-0 flex-1 bg-transparent outline-none" />
      </label>
      <Vide
        icone={<Search className="size-6" strokeWidth={1.7} />}
        titre="Bientôt"
        texte="La recherche dans Ebooks libres et gratuits, Wikisource et Gutenberg arrive à la prochaine étape."
      />
    </div>
  )
}
