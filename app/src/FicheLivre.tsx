import { useState, type ReactNode } from 'react'
import type { Notice } from './api'
import { typo } from './Couverture'

/** La fiche d'un livre : celle d'un livre rangé (pages/Livre.tsx) et l'aperçu d'un résultat de recherche. */
export function FicheLivre({
  notice,
  couverture,
  actions,
  details = [],
  children,
}: {
  notice: Notice
  couverture: ReactNode
  actions?: ReactNode
  details?: [string, string][]
  children?: ReactNode
}) {
  const roles = new Map<string, string[]>()
  for (const c of notice.contributeurs) roles.set(c.role, [...(roles.get(c.role) ?? []), c.nom])
  const lignes: [string, string][] = [
    ['Éditeur', notice.editeur ?? ''],
    ['Parution', notice.annee ?? ''],
    ['Pages', notice.pages ? String(notice.pages) : ''],
    ['Collection', notice.collection ?? ''],
    ...[...roles].map(([role, noms]): [string, string] => [role, noms.join(', ')]),
    ...details,
  ].filter(([, v]) => v) as [string, string][]

  return (
    <article className="flex flex-col gap-6 sm:grid sm:grid-cols-[200px_1fr] sm:items-start sm:gap-x-8">
      <div className="mx-auto w-[46%] max-w-[200px] sm:sticky sm:top-6 sm:w-full">{couverture}</div>

      <div className="flex min-w-0 flex-col gap-6">
        <header className="flex flex-col gap-1.5 text-center sm:text-left">
          <h1 className="text-[28px] leading-[1.02] font-extrabold" style={{ fontStretch: '75%' }}>
            {typo(notice.titre)}
          </h1>
          {notice.sous_titre && <p className="text-[15px] text-muted first-letter:uppercase">{typo(notice.sous_titre)}</p>}
          {notice.auteur && <p className="text-[15px] font-semibold">{notice.auteur}</p>}
        </header>

        {actions}

        {notice.resume && <Resume texte={notice.resume} />}

        {lignes.length > 0 && (
          <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 border-t border-line pt-4 text-sm">
            {lignes.map(([cle, valeur]) => (
              <div key={cle} className="contents">
                <dt className="text-faint">{cle}</dt>
                <dd className="min-w-0 break-words">{valeur}</dd>
              </div>
            ))}
          </dl>
        )}

        {notice.sujets.length > 0 && (
          <ul className="flex flex-wrap gap-1.5" aria-label="Sujets">
            {notice.sujets.map((s) => (
              <li key={s} className="rounded-full bg-surface-2 px-3 py-1.5 text-[13px] leading-none">
                {s}
              </li>
            ))}
          </ul>
        )}

        {children}
      </div>
    </article>
  )
}

function Resume({ texte }: { texte: string }) {
  const long = texte.length > 420
  const [ouvert, setOuvert] = useState(false)
  return (
    <section className="flex flex-col gap-2">
      <h2 className="text-[13px] font-semibold text-faint">Résumé de l'éditeur</h2>
      <p className={`text-[15px] leading-relaxed whitespace-pre-line ${long && !ouvert ? 'line-clamp-6' : ''}`}>{typo(texte)}</p>
      {long && (
        <button type="button" onClick={() => setOuvert(!ouvert)} className="self-start text-sm font-semibold text-accent-ink">
          {ouvert ? 'Réduire' : 'Lire la suite'}
        </button>
      )}
    </section>
  )
}

export const mo = (octets: number) => `${(octets / 1e6).toLocaleString('fr-FR', { maximumFractionDigits: 1 })} Mo`
