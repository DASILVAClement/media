import { useEffect, useState, type FormEvent } from 'react'
import { Library, Plus, X } from 'lucide-react'
import { api, type Livre, type Statut } from '../api'
import { Couverture, typo } from '../Couverture'
import { LienInterne, Vide } from '../ui'

const RAYONS: { cle: Statut; label: string }[] = [
  { cle: 'en_cours', label: 'En cours' },
  { cle: 'a_lire', label: 'À lire' },
  { cle: 'lu', label: 'Lus' },
]

export function Bibliotheque() {
  const [livres, setLivres] = useState<Livre[] | null>(null)
  const [erreur, setErreur] = useState('')
  const [rayon, setRayon] = useState<Statut | null>(null)
  const [retrait, setRetrait] = useState(false)

  const charger = () =>
    api.livres().then(
      (l) => {
        setLivres(l)
        setErreur('')
      },
      (e: Error) => setErreur(e.message),
    )

  useEffect(() => {
    charger()
  }, [])

  // Premier affichage : le premier rayon qui a des livres, « En cours » d'abord.
  const actif: Statut = rayon ?? RAYONS.find((r) => livres?.some((l) => l.statut === r.cle))?.cle ?? 'en_cours'
  const visibles = (livres ?? []).filter((l) => l.statut === actif)

  async function retirer(livre: Livre) {
    setLivres((l) => l?.filter((x) => x.id !== livre.id) ?? null)
    await api.retirer(livre.id).catch((e: Error) => {
      setErreur(e.message)
      charger()
    })
  }

  return (
    <div className="flex flex-col gap-5">
      <div className="flex items-end justify-between gap-3">
        <h1 className="titre">Bibliothèque</h1>
        {visibles.length > 0 && (
          <button type="button" onClick={() => setRetrait(!retrait)} className="h-9 rounded-lg px-3 text-sm font-semibold text-accent-ink">
            {retrait ? 'Terminé' : 'Modifier'}
          </button>
        )}
      </div>
      <div className="flex gap-1 rounded-lg bg-surface-2 p-1" role="tablist">
        {RAYONS.map(({ cle, label }) => {
          const n = livres?.filter((l) => l.statut === cle).length ?? 0
          return (
            <button
              key={cle}
              type="button"
              role="tab"
              aria-selected={actif === cle}
              onClick={() => setRayon(cle)}
              className={`h-9 flex-1 rounded-md text-sm font-medium transition ${actif === cle ? 'bg-surface text-fg shadow-sm' : 'text-muted'}`}
            >
              {label}
              {n > 0 && <span className="ml-1 tabular-nums text-faint">{n}</span>}
            </button>
          )
        })}
      </div>

      {erreur && <p className="rounded-lg bg-accent-weak px-3 py-2 text-sm">{erreur}</p>}

      {livres && visibles.length > 0 && (
        <ul className="grid grid-cols-3 gap-x-3 gap-y-5 sm:grid-cols-4 lg:grid-cols-6">
          {visibles.map((l) => (
            <li key={l.id} className="relative">
              <LienInterne vers={`/livre/${l.id}`} className="block">
                <Couverture id={l.id} titre={l.titre} auteur={l.auteur} image={l.a_couverture} />
                <p className="mt-1.5 line-clamp-2 text-[13px] leading-tight font-medium">{typo(l.titre)}</p>
                {l.auteur && <p className="line-clamp-1 text-xs text-faint">{l.auteur}</p>}
              </LienInterne>
              {retrait && (
                <button
                  type="button"
                  onClick={() => retirer(l)}
                  className="absolute -top-2 -right-2 flex size-8 items-center justify-center rounded-full bg-fg text-bg shadow"
                >
                  <X className="size-4" strokeWidth={2.4} />
                  <span className="sr-only">Retirer {l.titre}</span>
                </button>
              )}
            </li>
          ))}
        </ul>
      )}

      {livres && visibles.length === 0 && actif !== 'a_lire' && (
        <Vide
          icone={<Library className="size-6" strokeWidth={1.7} />}
          titre={actif === 'en_cours' ? 'Aucun livre en cours' : 'Aucun livre lu'}
          texte="Les livres ouverts dans la liseuse se rangent ici."
        />
      )}

      {livres && actif === 'a_lire' && <AjoutFiche apres={charger} />}
    </div>
  )
}

function AjoutFiche({ apres }: { apres: () => void }) {
  const [titre, setTitre] = useState('')
  const [auteur, setAuteur] = useState('')
  const [message, setMessage] = useState('')
  const [envoi, setEnvoi] = useState(false)

  async function envoyer(e: FormEvent) {
    e.preventDefault()
    if (!titre.trim()) return
    setEnvoi(true)
    try {
      await api.ajouterFiche(titre, auteur)
      setTitre('')
      setAuteur('')
      setMessage('')
      apres()
    } catch (err) {
      setMessage((err as Error).message)
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <form onSubmit={envoyer} className="flex flex-col gap-2 rounded-xl border border-line bg-surface p-4">
      <p className="text-[15px] font-semibold">Ajouter un titre à lire</p>
      <input
        id="ajout-titre"
        value={titre}
        onChange={(e) => setTitre(e.target.value)}
        placeholder="Titre"
        autoComplete="off"
        className="h-11 rounded-lg border border-line bg-bg px-3 outline-none focus:border-fg"
      />
      <input
        id="ajout-auteur"
        value={auteur}
        onChange={(e) => setAuteur(e.target.value)}
        placeholder="Auteur"
        autoComplete="off"
        className="h-11 rounded-lg border border-line bg-bg px-3 outline-none focus:border-fg"
      />
      {message && <p className="text-sm text-accent-ink">{message}</p>}
      <button
        type="submit"
        disabled={envoi || !titre.trim()}
        className="mt-1 flex h-11 items-center justify-center gap-1.5 rounded-lg bg-accent text-sm font-semibold text-on-accent disabled:opacity-40"
      >
        <Plus className="size-4" strokeWidth={2.4} /> Ajouter
      </button>
    </form>
  )
}
