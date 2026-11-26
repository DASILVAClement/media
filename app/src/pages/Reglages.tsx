import { useState } from 'react'
import { choisirTheme, themeChoisi, type Theme } from '../theme'

const THEMES: { cle: Theme; label: string }[] = [
  { cle: 'clair', label: 'Clair' },
  { cle: 'sombre', label: 'Sombre' },
  { cle: 'auto', label: 'Téléphone' },
]

export function Reglages() {
  const [theme, setTheme] = useState(themeChoisi)
  return (
    <div className="flex flex-col gap-5">
      <h1 className="titre">Réglages</h1>
      <section className="flex flex-col gap-2 rounded-2xl border border-line bg-surface p-4">
        <p className="text-[15px] font-semibold">Apparence de l'app</p>
        <div className="flex gap-1 rounded-full bg-surface-2 p-1">
          {THEMES.map(({ cle, label }) => (
            <button
              key={cle}
              type="button"
              aria-pressed={theme === cle}
              onClick={() => {
                choisirTheme(cle)
                setTheme(cle)
              }}
              className={`h-9 flex-1 rounded-full text-sm font-medium transition ${theme === cle ? 'bg-surface text-fg shadow-sm' : 'text-muted'}`}
            >
              {label}
            </button>
          ))}
        </div>
        <p className="text-[13px] text-muted">Les réglages de lecture (police, taille, thème des pages) seront dans la liseuse.</p>
      </section>
    </div>
  )
}
