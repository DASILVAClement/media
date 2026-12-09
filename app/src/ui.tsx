import type { ReactNode } from 'react'
import { surLien } from './router'

export function LienInterne({ vers, children, className = '' }: { vers: string; children: ReactNode; className?: string }) {
  return (
    <a href={vers} onClick={surLien(vers)} className={className}>
      {children}
    </a>
  )
}

/** Un écran encore vide : ce qu'il fera, et quand. */
export function Vide({ icone, titre, texte, children }: { icone: ReactNode; titre: string; texte: string; children?: ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-3 rounded-xl border border-line bg-surface px-6 py-10 text-center">
      <span className="flex size-12 items-center justify-center rounded-full bg-accent-weak text-accent-ink">{icone}</span>
      <p className="text-[15px] font-semibold">{titre}</p>
      <p className="max-w-xs text-sm text-muted">{texte}</p>
      {children}
    </div>
  )
}
