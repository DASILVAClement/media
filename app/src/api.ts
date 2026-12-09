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
  ajouterFiche: (titre: string, auteur: string) => requete<{ id: number }>('POST', '/api/livres', { titre, auteur }),
  retirer: (id: number) => requete<void>('DELETE', `/api/livres/${id}`),
}
