// Une adresse par écran : un petit routeur sur l'historique du navigateur, sans dépendance (repris de Daily).
import { useEffect, useState, type MouseEvent } from 'react'

export type Route =
  | { ecran: 'accueil' }
  | { ecran: 'bibliotheque' }
  | { ecran: 'livre'; id: number }
  | { ecran: 'chercher' }
  | { ecran: 'films' }
  | { ecran: 'reglages' }

export function lireRoute(chemin: string): Route {
  if (chemin.startsWith('/bibliotheque')) return { ecran: 'bibliotheque' }
  const livre = chemin.match(/^\/livre\/(\d+)/)
  if (livre) return { ecran: 'livre', id: Number(livre[1]) }
  if (chemin.startsWith('/chercher')) return { ecran: 'chercher' }
  if (chemin.startsWith('/films')) return { ecran: 'films' }
  if (chemin.startsWith('/reglages')) return { ecran: 'reglages' }
  return { ecran: 'accueil' }
}

export function aller(chemin: string, remplacer = false) {
  if (chemin === window.location.pathname + window.location.search) return
  if (remplacer) window.history.replaceState(null, '', chemin)
  else window.history.pushState(null, '', chemin)
  window.dispatchEvent(new Event('media:route'))
  window.scrollTo({ top: 0 })
}

export function useRoute(): Route {
  const [route, setRoute] = useState(() => lireRoute(window.location.pathname))
  useEffect(() => {
    const maj = () => setRoute(lireRoute(window.location.pathname))
    window.addEventListener('popstate', maj)
    window.addEventListener('media:route', maj)
    return () => {
      window.removeEventListener('popstate', maj)
      window.removeEventListener('media:route', maj)
    }
  }, [])
  return route
}

/** Un lien interne : garde le clic droit / Cmd+clic du navigateur, navigue sans recharger sinon. */
export function surLien(chemin: string) {
  return (e: MouseEvent) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return
    e.preventDefault()
    aller(chemin)
  }
}
