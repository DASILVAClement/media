import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { BookDown, Plus, Search, X } from 'lucide-react'
import { api, type Libre, type Resultat } from '../api'
import { Couverture, empreinte, typo } from '../Couverture'
import { FicheLivre } from '../FicheLivre'
import { aller } from '../router'
import { LienInterne, Vide } from '../ui'

const lireQ = () => new URLSearchParams(window.location.search).get('q') ?? ''
// Au retour d'une fiche, la liste revient sans refaire la recherche (quelques secondes à la BnF).
const deja = new Map<string, { resultats: Resultat[]; bnf: boolean }>()
const couverture = (r: Resultat) => (r.isbns.length ? `/api/couvertures?${r.isbns.map((i) => `isbn=${i}`).join('&')}` : undefined)

export function Chercher() {
  const [texte, setTexte] = useState(lireQ)
  const [q, setQ] = useState(lireQ)
  const [reponse, setReponse] = useState<{ resultats: Resultat[]; bnf: boolean } | null>(null)
  const [chargement, setChargement] = useState(false)
  const [erreur, setErreur] = useState('')
  const [ouvert, setOuvert] = useState<Resultat | null>(null)
  const champ = useRef<HTMLInputElement>(null)
  const fermer = useCallback(() => setOuvert(null), [])

  useEffect(() => {
    if (q.trim().length < 2) {
      setReponse(null)
      return
    }
    const connu = deja.get(q.trim())
    if (connu) {
      setReponse(connu)
      return
    }
    let annule = false
    setChargement(true)
    setErreur('')
    api
      .rechercher(q.trim())
      .then(
        (r) => {
          deja.set(q.trim(), r)
          if (!annule) setReponse(r)
        },
        (e: Error) => !annule && setErreur(e.message),
      )
      .finally(() => !annule && setChargement(false))
    return () => {
      annule = true
    }
  }, [q])

  // Retour arrière du navigateur : la recherche suit l'adresse.
  useEffect(() => {
    const maj = () => {
      setQ(lireQ())
      setTexte(lireQ())
    }
    window.addEventListener('popstate', maj)
    return () => window.removeEventListener('popstate', maj)
  }, [])

  function envoyer(e: FormEvent) {
    e.preventDefault()
    const propre = texte.trim()
    if (propre.length < 2) return
    champ.current?.blur()
    aller(`/chercher?q=${encodeURIComponent(propre)}`)
    setQ(propre)
  }

  const resultats = reponse?.resultats ?? []

  return (
    <div className="flex flex-col gap-5">
      <h1 className="titre">Chercher</h1>
      <form onSubmit={envoyer} role="search">
        <label className="flex h-12 items-center gap-2.5 rounded-xl border border-line bg-surface px-3.5 text-muted focus-within:border-fg">
          <Search className="size-5 flex-none" strokeWidth={1.7} />
          <input
            ref={champ}
            type="search"
            enterKeyHint="search"
            value={texte}
            onChange={(e) => setTexte(e.target.value)}
            placeholder="Un titre, un auteur…"
            className="min-w-0 flex-1 bg-transparent text-fg outline-none"
          />
        </label>
      </form>

      {erreur && <p className="rounded-lg bg-accent-weak px-3 py-2 text-sm">{erreur}</p>}
      {reponse && !reponse.bnf && (
        <p className="rounded-lg bg-surface-2 px-3 py-2 text-sm">La BnF ne répond pas : seuls les ebooks gratuits sont affichés.</p>
      )}

      {chargement && <Squelettes />}

      {!chargement && reponse && resultats.length === 0 && (
        <Vide icone={<Search className="size-6" strokeWidth={1.7} />} titre="Aucun livre trouvé" texte={`Rien pour « ${q} » à la BnF ni dans les sources gratuites.`} />
      )}

      {!chargement && resultats.length > 0 && (
        <ul className="flex flex-col">
          {resultats.map((r) => (
            <li key={r.cle} className="border-b border-line last:border-0">
              <button type="button" onClick={() => setOuvert(r)} className="flex w-full gap-3.5 py-3 text-left">
                <div className="w-14 flex-none">
                  <Couverture id={empreinte(r.cle)} titre={r.titre} auteur={r.auteur} src={couverture(r)} />
                </div>
                <div className="flex min-w-0 flex-col gap-0.5">
                  <p className="line-clamp-2 text-[15px] leading-snug font-semibold">{typo(r.titre)}</p>
                  {r.auteur && <p className="line-clamp-1 text-sm">{r.auteur}</p>}
                  <p className="line-clamp-1 text-[13px] text-faint">
                    {[r.annee, r.editeur, r.editions > 1 ? `${r.editions} éditions` : ''].filter(Boolean).join(' · ')}
                  </p>
                  <div className="mt-1 flex flex-wrap gap-1.5">
                    {r.libres.length > 0 && (
                      <span className="rounded bg-accent px-1.5 py-0.5 text-[11px] font-semibold text-on-accent">Ebook gratuit</span>
                    )}
                    {r.livre_id && <span className="rounded bg-surface-2 px-1.5 py-0.5 text-[11px] font-semibold">Dans la bibliothèque</span>}
                  </div>
                </div>
              </button>
            </li>
          ))}
        </ul>
      )}

      {!q && (
        <p className="text-sm text-muted">
          Tous les livres en français du catalogue de la BnF. Les ebooks gratuits viennent d'Ebooks libres et gratuits, de
          Wikisource et de Project Gutenberg.
        </p>
      )}

      {ouvert && <Apercu resultat={ouvert} fermer={fermer} />}
    </div>
  )
}

function Squelettes() {
  return (
    <ul className="flex flex-col" aria-label="Recherche en cours">
      {[0, 1, 2, 3].map((i) => (
        <li key={i} className="flex gap-3.5 border-b border-line py-3 last:border-0">
          <div className="aspect-[2/3] w-14 flex-none animate-pulse rounded-[2px] bg-surface-2" />
          <div className="flex flex-1 flex-col gap-2 pt-1">
            <div className="h-4 w-3/4 animate-pulse rounded bg-surface-2" />
            <div className="h-3.5 w-1/2 animate-pulse rounded bg-surface-2" />
          </div>
        </li>
      ))}
    </ul>
  )
}

/** Un résultat ouvert : sa fiche par-dessus la liste, en plein écran sur le téléphone, au centre sur l'ordinateur. */
function Apercu({ resultat, fermer }: { resultat: Resultat; fermer: () => void }) {
  const [envoi, setEnvoi] = useState<Libre | 'fiche' | null>(null)
  const [erreur, setErreur] = useState('')

  useEffect(() => {
    const touche = (e: KeyboardEvent) => e.key === 'Escape' && fermer()
    document.addEventListener('keydown', touche)
    document.body.style.overflow = 'hidden'
    return () => {
      document.removeEventListener('keydown', touche)
      document.body.style.overflow = ''
    }
  }, [fermer])

  async function ajouter(libre?: Libre) {
    setEnvoi(libre ?? 'fiche')
    setErreur('')
    try {
      const { id } = await api.ajouterFiche(resultat.titre, resultat.auteur, libre)
      aller(`/livre/${id}`)
    } catch (e) {
      setErreur((e as Error).message)
      setEnvoi(null)
    }
  }

  const [premiere, ...autres] = resultat.libres
  const actions = (
    <div className="flex flex-col gap-2">
      {resultat.livre_id ? (
        <LienInterne
          vers={`/livre/${resultat.livre_id}`}
          className="flex h-11 items-center justify-center rounded-lg bg-accent text-sm font-semibold text-on-accent"
        >
          Dans la bibliothèque · Ouvrir
        </LienInterne>
      ) : (
        <>
          {premiere && (
            <button
              type="button"
              disabled={envoi !== null}
              onClick={() => ajouter(premiere)}
              className="flex h-11 items-center justify-center gap-1.5 rounded-lg bg-accent text-sm font-semibold text-on-accent disabled:opacity-40"
            >
              <BookDown className="size-4" strokeWidth={2} />
              {envoi === premiere ? 'Téléchargement…' : `Ajouter avec l'ebook · ${premiere.nom}`}
            </button>
          )}
          {autres.map((l) => (
            <button
              key={`${l.source}:${l.source_id}`}
              type="button"
              disabled={envoi !== null}
              onClick={() => ajouter(l)}
              className="flex h-11 items-center justify-center gap-1.5 rounded-lg border border-line text-sm font-semibold disabled:opacity-40"
            >
              {envoi === l ? 'Téléchargement…' : `Ebook de ${l.nom}`}
            </button>
          ))}
          <button
            type="button"
            disabled={envoi !== null}
            onClick={() => ajouter()}
            className={`flex h-11 items-center justify-center gap-1.5 rounded-lg text-sm font-semibold disabled:opacity-40 ${premiere ? 'text-accent-ink' : 'bg-accent text-on-accent'}`}
          >
            <Plus className="size-4" strokeWidth={2.4} />
            {envoi === 'fiche' ? 'Ajout…' : premiere ? 'Ajouter à « À lire » sans ebook' : 'Ajouter à « À lire »'}
          </button>
        </>
      )}
      {erreur && <p className="text-sm text-accent-ink">{erreur}</p>}
    </div>
  )

  return (
    <div className="fixed inset-0 z-50 flex items-stretch justify-center bg-black/40 lg:items-center lg:p-8" onClick={fermer}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label={resultat.titre}
        onClick={(e) => e.stopPropagation()}
        className="w-full overflow-y-auto bg-bg lg:max-h-full lg:max-w-3xl lg:rounded-xl lg:shadow-2xl"
      >
        <div
          className="sticky top-0 z-10 flex justify-end bg-bg/90 px-3 backdrop-blur"
          style={{ paddingTop: 'max(env(safe-area-inset-top), 0.5rem)' }}
        >
          <button type="button" onClick={fermer} className="flex size-11 items-center justify-center rounded-full text-muted">
            <X className="size-5" strokeWidth={1.8} />
            <span className="sr-only">Fermer</span>
          </button>
        </div>
        <div className="px-5 pb-10 lg:px-8" style={{ paddingBottom: 'max(env(safe-area-inset-bottom), 2.5rem)' }}>
          <FicheLivre
            notice={resultat}
            couverture={<Couverture id={empreinte(resultat.cle)} titre={resultat.titre} auteur={resultat.auteur} src={couverture(resultat)} />}
            actions={actions}
            details={[['Éditions', resultat.editions > 1 ? `${resultat.editions} à la BnF` : '']]}
          />
        </div>
      </div>
    </div>
  )
}
