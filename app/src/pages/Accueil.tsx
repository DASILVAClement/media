import { BookOpen } from 'lucide-react'
import { LienInterne, Vide } from '../ui'

export function Accueil() {
  return (
    <div className="flex flex-col gap-6">
      <div>
        <p className="eyebrow">En ce moment</p>
        <h1 className="titre">Rien en cours</h1>
      </div>
      <Vide
        icone={<BookOpen className="size-6" strokeWidth={1.7} />}
        titre="Ta pile est vide"
        texte="Cherche un classique gratuit et ajoute-le : il apparaîtra ici, prêt à reprendre à la bonne page."
      >
        <LienInterne vers="/chercher" className="mt-1 rounded-full bg-accent px-5 py-2.5 text-sm font-semibold text-on-accent">
          Chercher un livre
        </LienInterne>
      </Vide>
    </div>
  )
}
