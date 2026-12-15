/**
 * Stepped "boil" — swaps between a handful of SVG turbulence filters
 * on an interval so headings look hand-redrawn frame to frame
 * (Squigglevision-style), rather than smoothly animated.
 *
 * Applies only to elements flagged with [data-boil]; never body text.
 * No-ops entirely under prefers-reduced-motion.
 */
const FILTERS = ['url(#boil-0)', 'url(#boil-1)', 'url(#boil-2)', 'url(#boil-3)'];
const STEP_MS = 110; // ~9fps

export function initBoil() {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }

  const els = document.querySelectorAll('[data-boil]');
  if (!els.length) return;

  let i = 0;
  setInterval(() => {
    i = (i + 1) % FILTERS.length;
    els.forEach((el) => {
      el.style.filter = FILTERS[i];
    });
  }, STEP_MS);
}
