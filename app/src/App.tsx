import { useEffect } from 'react'
import { BookOpen, Clapperboard, Library, Search, SlidersHorizontal } from 'lucide-react'
import { useRoute, type Route } from './router'
import { LienInterne } from './ui'
import { Logo } from './Logo'
import { Accueil } from './pages/Accueil'
import { Bibliotheque } from './pages/Bibliotheque'
import { Chercher } from './pages/Chercher'
import { Livre } from './pages/Livre'
import { Films } from './pages/Films'
import { Reglages } from './pages/Reglages'

type Onglet = { vers: string; label: string; icone: typeof BookOpen; actif: (r: Route) => boolean; bientot?: boolean }

const ONGLETS: Onglet[] = [
  { vers: '/', label: 'Lire', icone: BookOpen, actif: (r) => r.ecran === 'accueil' },
  { vers: '/bibliotheque', label: 'Bibliothèque', icone: Library, actif: (r) => r.ecran === 'bibliotheque' || r.ecran === 'livre' },
  { vers: '/chercher', label: 'Chercher', icone: Search, actif: (r) => r.ecran === 'chercher' },
  { vers: '/films', label: 'Films', icone: Clapperboard, actif: (r) => r.ecran === 'films', bientot: true },
]

export default function App() {
  const route = useRoute()

  // Cache la barre du bas quand un champ a le focus (comme Patrimoine et Daily) : sur iOS le clavier la pousse vers
  // le haut, par-dessus la zone qu'on tape.
  useEffect(() => {
    const champ = (el: EventTarget | null) =>
      el instanceof HTMLElement && ['INPUT', 'TEXTAREA', 'SELECT'].includes(el.tagName)
    const entre = (e: FocusEvent) => champ(e.target) && document.body.classList.add('keyboard-open')
    const sort = (e: FocusEvent) => champ(e.target) && document.body.classList.remove('keyboard-open')
    document.addEventListener('focusin', entre)
    document.addEventListener('focusout', sort)
    return () => {
      document.removeEventListener('focusin', entre)
      document.removeEventListener('focusout', sort)
      document.body.classList.remove('keyboard-open')
    }
  }, [])

  let ecran
  switch (route.ecran) {
    case 'bibliotheque':
      ecran = <Bibliotheque />
      break
    case 'livre':
      ecran = <Livre key={route.id} id={route.id} />
      break
    case 'chercher':
      ecran = <Chercher />
      break
    case 'films':
      ecran = <Films />
      break
    case 'reglages':
      ecran = <Reglages />
      break
    default:
      ecran = <Accueil />
  }

  return (
    <div className="lg:flex">
      {/* Ordinateur : menu latéral, comme Patrimoine et Daily. */}
      <aside className="sticky top-0 hidden h-dvh w-[240px] flex-none flex-col gap-6 border-r border-line bg-surface px-4 py-6 lg:flex">
        <div className="flex items-center gap-2.5 px-2">
          <Logo taille={34} />
          <span className="text-[15px] font-semibold">Media</span>
        </div>
        <nav className="flex flex-col gap-0.5" aria-label="Navigation principale">
          {ONGLETS.map(({ vers, label, icone: Icone, actif, bientot }) => {
            const on = actif(route)
            return (
              <LienInterne
                key={vers}
                vers={vers}
                className={`flex h-10 items-center gap-3 rounded-[10px] px-2.5 text-sm font-medium ${on ? 'bg-accent-weak text-fg' : 'text-muted'} ${bientot && !on ? 'opacity-50' : ''}`}
              >
                <Icone className={`size-5 flex-none ${on ? 'text-accent-ink' : ''}`} strokeWidth={1.7} />
                {label}
                {bientot && <span className="ml-auto text-xs text-faint">bientôt</span>}
              </LienInterne>
            )
          })}
        </nav>
        <div className="mt-auto px-2.5">
          <LienInterne vers="/reglages" className={`flex items-center gap-2.5 text-sm font-medium ${route.ecran === 'reglages' ? 'text-fg' : 'text-muted'}`}>
            <SlidersHorizontal className="size-[18px]" strokeWidth={1.7} /> Réglages
          </LienInterne>
        </div>
      </aside>

      {/* Téléphone : barre du haut fixe, comme le QG et Daily — la marque, et les réglages toujours à portée. */}
      <header className="sticky top-0 z-30 border-b border-line bg-bg lg:hidden" style={{ paddingTop: 'env(safe-area-inset-top)' }}>
        <div className="mx-auto flex h-12 max-w-lg items-center justify-between gap-3 px-4">
          <LienInterne vers="/" className="flex items-center gap-2.5">
            <Logo taille={30} />
            <span className="text-[15px] font-semibold">Media</span>
          </LienInterne>
          <LienInterne
            vers="/reglages"
            className={`flex size-11 items-center justify-center rounded-xl ${route.ecran === 'reglages' ? 'bg-accent-weak text-accent-ink' : 'text-muted'}`}
          >
            <SlidersHorizontal className="size-5" strokeWidth={1.7} />
            <span className="sr-only">Réglages</span>
          </LienInterne>
        </div>
      </header>

      <main className="mx-auto w-full max-w-lg px-5 pb-28 lg:max-w-[1100px] lg:px-10 lg:pb-12">
        <div className="pt-5 lg:pt-8">{ecran}</div>
      </main>

      {/* Téléphone : la barre du bas de Patrimoine et Daily — translucide, une pastille derrière l'icône active, des
          cibles de 56 px au-dessus de la zone de sécurité de l'iPhone. Cachée quand le clavier est ouvert. */}
      <nav
        className="mobile-nav fixed inset-x-0 bottom-0 z-40 border-t border-line bg-surface/80 backdrop-blur-xl backdrop-saturate-150 lg:hidden"
        style={{ paddingBottom: 'env(safe-area-inset-bottom)' }}
        aria-label="Navigation principale"
      >
        <div className="mx-auto flex max-w-lg items-stretch">
          {ONGLETS.map(({ vers, label, icone: Icone, actif, bientot }) => {
            const on = actif(route)
            return (
              <LienInterne
                key={vers}
                vers={vers}
                className={`flex h-14 min-w-0 flex-1 flex-col items-center justify-center gap-0.5 text-[11px] transition ${on ? 'font-semibold text-accent-ink' : 'font-medium text-muted'} ${bientot && !on ? 'opacity-45' : ''}`}
              >
                <span className={`flex h-7 w-12 items-center justify-center rounded-full ${on ? 'bg-accent-weak' : ''}`}>
                  <Icone className="size-5" strokeWidth={1.7} />
                </span>
                <span className="max-w-full truncate px-0.5">{label}</span>
              </LienInterne>
            )
          })}
        </div>
      </nav>
    </div>
  )
}
