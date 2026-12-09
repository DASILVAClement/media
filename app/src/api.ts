export type Statut = 'a_lire' | 'en_cours' | 'lu'

export type Livre = {
  id: number
  titre: string
  auteur: string
  statut: Statut
  progression: number
  ebook: boolean
  a_couverture: boolean
  isbn: string | null
  editeur: string | null
  annee: string | null
  ajoute_le: string
}

export type Contributeur = { nom: string; role: string }

/** Ce que la BnF dit d'un livre : commun à la fiche d'un livre rangé et à un résultat de recherche. */
export type Notice = {
  titre: string
  sous_titre: string | null
  auteur: string
  editeur: string | null
  annee: string | null
  pages: number | null
  collection: string | null
  resume: string | null
  sujets: string[]
  contributeurs: Contributeur[]
}

export type Fiche = Notice & {
  id: number
  statut: Statut
  progression: number
  isbn: string | null
  ark: string | null
  ajoute_le: string
  fini_le: string | null
  ebook: boolean
  source: string | null
  source_nom: string | null
  taille: number
  a_couverture: boolean
}

export type Libre = { source: string; source_id: string; nom: string }

export type Resultat = Notice & {
  cle: string
  editions: number
  isbns: string[]
  libres: Libre[]
  livre_id: number | null
}

export class ErreurApi extends Error {
  statut: number
  constructor(statut: number, message: string) {
    super(message)
    this.statut = statut
  }
}

async function requete<T>(methode: string, chemin: string, corps?: unknown): Promise<T> {
  const reponse = await fetch(chemin, {
    method: methode,
    headers: corps === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: corps === undefined ? undefined : JSON.stringify(corps),
  })
  // Session Pocket ID expirée : oauth2-proxy répond 401 aux appels de l'API, on repasse par la connexion.
  if (reponse.status === 401) {
    window.location.href = '/oauth2/sign_in?rd=' + encodeURIComponent(window.location.href)
    throw new ErreurApi(401, 'Connexion expirée')
  }
  if (!reponse.ok) {
    const detail = await reponse.json().then((j) => j?.detail, () => undefined)
    throw new ErreurApi(reponse.status, typeof detail === 'string' ? detail : `Erreur ${reponse.status}`)
  }
  return (reponse.status === 204 ? undefined : await reponse.json()) as T
}

export const api = {
  livres: () => requete<Livre[]>('GET', '/api/livres'),
  livre: (id: number) => requete<Fiche>('GET', `/api/livres/${id}`),
  ajouterFiche: (titre: string, auteur: string, libre?: Libre) =>
    requete<{ id: number }>('POST', '/api/livres', { titre, auteur, source: libre?.source, source_id: libre?.source_id }),
  statut: (id: number, statut: Statut) => requete<Fiche>('PATCH', `/api/livres/${id}`, { statut }),
  libres: (id: number) => requete<Libre[]>('GET', `/api/livres/${id}/libres`),
  ajouterEbook: (id: number, libre: Libre) => requete<Fiche>('POST', `/api/livres/${id}/ebook`, libre),
  retirer: (id: number) => requete<void>('DELETE', `/api/livres/${id}`),
  rechercher: (q: string) => requete<{ resultats: Resultat[]; bnf: boolean }>('GET', `/api/recherche?q=${encodeURIComponent(q)}`),
}
