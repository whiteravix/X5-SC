import { Heart, SearchX } from 'lucide-react'
import { AnimatePresence, motion, useIsPresent } from 'motion/react'
import { useState, type ReactNode } from 'react'
import { useLocation } from 'react-router-dom'
import { GameCard } from '../../components/GameCard'
import { Button } from '../../components/ui/Button'
import { focusElement } from '../../lib/spatialNav'
import { ActiveFilters } from './ActiveFilters'
import { FilterPanel } from './FilterPanel'
import { GenreRail } from './GenreRail'
import { SortSelect } from './SortSelect'
import { TopCharts } from './TopCharts'
import { Spotlight } from './Spotlight'
import { useGameFilters } from './useGameFilters'
import { t } from '../../lib/i18n'
import { APP_PAGE } from '../game/DownloadButton'
import { Download } from 'lucide-react'

const PAGE = 24
// Quantos jogos cada busca já mostrou: o Voltar reencontra o card mesmo que ele esteja além da primeira página
const shownBySearch = new Map<string, number>()

// Renderizar os 362 jogos de uma vez travava a volta da página do jogo (~250 ms numa tarefa só); a grade cresce de 24 em 24
function usePagedCount() {
  const { search } = useLocation()
  const [, rerender] = useState(0)
  const shown = shownBySearch.get(search) ?? PAGE
  const showMore = () => {
    shownBySearch.set(search, shown + PAGE)
    rerender((n) => n + 1)
  }
  return [shown, showMore] as const
}

// Card saindo da grade (filtro ou ordem nova) ainda fica no DOM enquanto anima: inert tira ele do foco,
// senão o foco caía nele e sumia junto
function GridItem({ children }: { children: ReactNode }) {
  const present = useIsPresent()
  return (
    <motion.div
      layout
      inert={!present}
      className="relative focus-within:z-10"
      initial={{ opacity: 0, scale: 0.94 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.94, transition: { duration: 0.15 } }}
      transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
    >
      {children}
    </motion.div>
  )
}

export function BrowsePage() {
  const catalog = useGameFilters()
  const { filters, results, toggle, set, clear, activeCount } = catalog
  const onlyWishlist = filters.wishlist && activeCount === 1
  const [shown, showMore] = usePagedCount()

  return (
    <div className="mx-auto max-w-[140rem] space-y-14 px-8 pt-6 pb-10">
      <section
        className="relative overflow-hidden rounded-2xl border border-white/10 bg-black bg-cover bg-center px-6 py-14 text-center"
        style={{ backgroundImage: "url('/xg5-hero.jpg')" }}
      >
        <div className="absolute inset-0 bg-black/45" aria-hidden />
        <div className="relative">
        <h1 className="text-3xl font-bold tracking-tight">دانلود بازی های PS5</h1>
        <p className="mx-auto mt-4 max-w-xl text-sm leading-7 text-muted">
          نصب و دانلود بازی در کنسول. بدون FTP و یا سیستم دیگه ای.
        </p>
        <a
          href={APP_PAGE}
          target="_blank"
          rel="noreferrer"
          className="mt-7 inline-flex h-12 items-center gap-2 rounded-md bg-accent px-6 text-[0.9375rem] font-medium text-accent-fg transition-colors hover:bg-accent-hover focus-visible:bg-accent-hover"
        >
          <Download className="size-4" />
          دریافت اپلیکیشن
        </a>
        </div>
      </section>
      <Spotlight />
      <TopCharts />
      {/* Escolher um gênero só filtra a grade abaixo: o foco fica no gênero e a tela não pula */}
      <GenreRail selected={filters.genre} onSelect={(genre) => toggle('genre', genre)} />

      <section id="catalog" className="grid scroll-mt-20 grid-cols-[1fr_16.25rem] gap-10">
        <div className="min-w-0">
          <div className="flex items-center justify-between gap-3">
            <div>
              <h2 className="text-xl font-semibold tracking-tight">
                {filters.q ? t('catalog.resultsFor', { query: filters.q }) : filters.wishlist ? t('catalog.favorites') : t('catalog.library')}
              </h2>
              <p className="mt-0.5 text-sm text-subtle tabular-nums">
                {t('browse.games', { count: results.length })}
              </p>
            </div>
            <SortSelect value={filters.sort} onChange={(v) => set('sort', v === 'relevance' ? null : v)} />
          </div>

          <div className="mt-4 empty:hidden">
            <ActiveFilters {...catalog} />
          </div>

          {results.length > 0 ? (
            // A região inclui o "Show more": as setas verticais não pulam para o painel fixo de filtros ao lado
            <div data-nav-region>
            <div className="mt-6 grid grid-cols-[repeat(auto-fill,minmax(13.5rem,1fr))] gap-x-4 gap-y-8">
              {/* Ao filtrar ou ordenar, as capas deslizam para o novo lugar em vez de saltar */}
              <AnimatePresence initial={false} mode="popLayout">
                {results.slice(0, shown).map((game, i) => (
                  <GridItem key={game.id}>
                    <GameCard game={game} eager={i < 8} />
                  </GridItem>
                ))}
              </AnimatePresence>
            </div>
            {shown < results.length && (
              <div className="mt-10 flex justify-center">
                <Button
                  variant="outline"
                  onClick={() => {
                    showMore()
                    // O foco segue para o primeiro jogo que acabou de aparecer
                    requestAnimationFrame(() => focusElement(document.querySelectorAll('#catalog [data-slug]')[shown]))
                  }}
                >
                  {t('about.showMore')}
                  <span className="text-subtle tabular-nums">{results.length - shown}</span>
                </Button>
              </div>
            )}
            </div>
          ) : (
            <div className="mt-6 flex flex-col items-center px-6 py-20 text-center">
              {onlyWishlist ? <Heart className="size-8 text-subtle" /> : <SearchX className="size-8 text-subtle" />}
              <h3 className="mt-4 font-semibold">
                {filters.q
                  ? `Nothing found for “${filters.q}”`
                  : onlyWishlist
                    ? t('catalog.empty.wishlistTitle')
                    : t('catalog.empty.filtersTitle')}
              </h3>
              <p className="mt-1 max-w-sm text-sm text-muted">
                {onlyWishlist
                  ? t('catalog.empty.wishlistHint')
                  : t('catalog.empty.filtersHint')}
              </p>
              <Button variant="outline" className="mt-6" data-autofocus onClick={clear}>
                Browse the full library
              </Button>
            </div>
          )}
        </div>

        <aside data-nav-region>
          <div className="scrollbar-none sticky top-20 max-h-[calc(100dvh-9rem)] overflow-y-auto px-1 pb-6">
            <FilterPanel {...catalog} />
          </div>
        </aside>
      </section>
    </div>
  )
}
