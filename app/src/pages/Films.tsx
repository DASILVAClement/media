import { Clapperboard } from 'lucide-react'
import { Vide } from '../ui'

export function Films() {
  return (
    <div className="flex flex-col gap-5">
      <h1 className="titre">Films</h1>
      <Vide
        icone={<Clapperboard className="size-6" strokeWidth={1.7} />}
        titre="Pas encore"
        texte="Les films viendront après les livres, quand on saura d'où ils viennent."
      />
    </div>
  )
}
