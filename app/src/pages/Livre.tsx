import { useEffect, useState } from 'react'
import { BookDown, ChevronLeft, ExternalLink } from 'lucide-react'
import { api, ErreurApi, type Fiche, type Libre, type Statut } from '../api'
import { Couverture } from '../Couverture'
import { FicheLivre, mo } from '../FicheLivre'
import { aller } from '../router'
import { LienInterne, Vide } from '../ui'

const STATUTS: { cle: Statut; label: string }[] = [
  { cle: 'a_lire', label: 'À lire' },
  { cle: 'en_cours', label: 'En cours' },
  { cle: 'lu', label: 'Lu' },
]

export function Livre({ id }: { id: number }) {
  const [fiche, setFiche] = useState<Fiche | null>(null)
  const [erreur, setErreur] = useState('')
  const [introuvable, setIntrouvable] = useState(false)

  useEffect(() => {
    api.livre(id).then(setFiche, (e: Error) => (e instanceof ErreurApi && e.statut === 404 ? setIntrouvable(true) : setErreur(e.message)))
  }, [id])

  async function changerStatut(statut: Statut) {
    if (!fiche || fiche.statut === statut) return
    setFiche({ ...fiche, statut })
    await api.statut(id, statut).then(setFiche, (e: Error) => setErreur(e.message))
  }

  return (
    <div className="flex flex-col gap-5">
      <LienInterne vers="/bibliotheque" className="-ml-1 flex items-center gap-0.5 self-start text-sm font-medium text-muted">
        <ChevronLeft className="size-5" strokeWidth={1.7} /> Bibliothèque
      </LienInterne>

      {erreur && <p className="rounded-lg bg-accent-weak px-3 py-2 text-sm">{erreur}</p>}
      {introuvable && <Vide icone={<ChevronLeft className="size-6" />} titre="Livre introuvable" texte="Il a été retiré de la bibliothèque." />}

      {fiche && (
        <FicheLivre
          notice={fiche}
          couverture={<Couverture id={fiche.id} titre={fiche.titre} auteur={fiche.auteur} image={fiche.a_couverture} />}
          details={[['ISBN', fiche.isbn ?? '']]}
          actions={
            <div className="flex flex-col gap-3">
              <div className="flex gap-1 rounded-lg bg-surface-2 p-1" role="radiogroup" aria-label="Statut">
                {STATUTS.map(({ cle, label }) => (
                  <button
                    key={cle}
                    type="button"
                    role="radio"
                    aria-checked={fiche.statut === cle}
                    onClick={() => changerStatut(cle)}
                    className={`h-9 flex-1 rounded-md text-sm font-medium transition ${fiche.statut === cle ? 'bg-surface text-fg shadow-sm' : 'text-muted'}`}
                  >
                    {label}
                  </button>
                ))}
              </div>
              <Ebook fiche={fiche} apres={setFiche} />
            </div>
          }
        >
          <div className="flex flex-col items-start gap-4 border-t border-line pt-4">
            {fiche.ark && (
              <a
                href={`https://catalogue.bnf.fr/${fiche.ark}`}
                target="_blank"
                rel="noreferrer"
                className="flex items-center gap-1.5 text-sm text-muted"
              >
                Notice de la BnF <ExternalLink className="size-3.5" strokeWidth={1.8} />
              </a>
            )}
            <Retrait id={fiche.id} />
          </div>
        </FicheLivre>
      )}
    </div>
  )
}

/** L'ebook du livre, ou ceux des sources libres qui l'ont. */
function Ebook({ fiche, apres }: { fiche: Fiche; apres: (f: Fiche) => void }) {
  const [libres, setLibres] = useState<Libre[] | null>(null)
  const [envoi, setEnvoi] = useState(false)
  const [erreur, setErreur] = useState('')

  useEffect(() => {
    if (!fiche.ebook) api.libres(fiche.id).then(setLibres, () => setLibres([]))
  }, [fiche.id, fiche.ebook])

  if (fiche.ebook) {
    return (
      <p className="flex items-center gap-2 rounded-lg border border-line px-3 py-2.5 text-sm">
        <BookDown className="size-4.5 flex-none text-accent-ink" strokeWidth={1.8} />
        <span>
          Ebook · {fiche.source_nom} · {mo(fiche.taille)}
        </span>
      </p>
    )
  }
  if (libres === null) return <p className="text-sm text-faint">Recherche d'un ebook gratuit…</p>
  if (libres.length === 0) {
    return <p className="text-sm text-faint">Aucun ebook gratuit dans Ebooks libres et gratuits, Wikisource ni Project Gutenberg.</p>
  }

  async function ajouter(libre: Libre) {
    setEnvoi(true)
    setErreur('')
    try {
      apres(await api.ajouterEbook(fiche.id, libre))
    } catch (e) {
      setErreur((e as Error).message)
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <div className="flex flex-col gap-2">
      {libres.map((l, i) => (
        <button
          key={`${l.source}:${l.source_id}`}
          type="button"
          disabled={envoi}
          onClick={() => ajouter(l)}
          className={`flex h-11 items-center justify-center gap-1.5 rounded-lg text-sm font-semibold disabled:opacity-40 ${i === 0 ? 'bg-accent text-on-accent' : 'border border-line'}`}
        >
          <BookDown className="size-4" strokeWidth={2} /> {envoi && i === 0 ? 'Téléchargement…' : `Ebook gratuit · ${l.nom}`}
        </button>
      ))}
      {erreur && <p className="text-sm text-accent-ink">{erreur}</p>}
    </div>
  )
}

function Retrait({ id }: { id: number }) {
  const [confirmer, setConfirmer] = useState(false)
  const [erreur, setErreur] = useState('')

  async function retirer() {
    try {
      await api.retirer(id)
      aller('/bibliotheque', true)
    } catch (e) {
      setErreur((e as Error).message)
    }
  }

  if (!confirmer) {
    return (
      <button type="button" onClick={() => setConfirmer(true)} className="text-sm font-semibold text-accent-ink">
        Retirer de la bibliothèque
      </button>
    )
  }
  return (
    <div className="flex flex-wrap items-center gap-2">
      <button type="button" onClick={retirer} className="h-9 rounded-lg bg-fg px-3 text-sm font-semibold text-bg">
        Retirer
      </button>
      <button type="button" onClick={() => setConfirmer(false)} className="h-9 rounded-lg px-3 text-sm font-medium text-muted">
        Annuler
      </button>
      {erreur && <p className="w-full text-sm text-accent-ink">{erreur}</p>}
    </div>
  )
}
