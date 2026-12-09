// Thème : clair par défaut comme Daily, sombre au choix, ou celui du téléphone. Préférence propre à l'appareil.
export type Theme = 'sombre' | 'clair' | 'auto'

const CLE = 'media:theme'

export function themeChoisi(): Theme {
  try {
    const t = localStorage.getItem(CLE)
    if (t === 'clair' || t === 'auto' || t === 'sombre') return t
  } catch {
    // stockage indisponible
  }
  return 'clair'
}

function appliquer(theme: Theme) {
  const clair = theme === 'clair' || (theme === 'auto' && window.matchMedia('(prefers-color-scheme: light)').matches)
  document.documentElement.dataset.theme = clair ? 'light' : 'dark'
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', clair ? '#ffffff' : '#111111')
}

export function choisirTheme(theme: Theme) {
  try {
    localStorage.setItem(CLE, theme)
  } catch {
    // le choix ne survivra pas au rechargement, tant pis
  }
  appliquer(theme)
}

export function initialiserTheme() {
  appliquer(themeChoisi())
  window.matchMedia('(prefers-color-scheme: light)').addEventListener('change', () => appliquer(themeChoisi()))
}
