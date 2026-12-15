import { gsap } from 'gsap';

/**
 * Unfolds a panel downward like a letter: a heavy slow fold-open past
 * flat, then an "ironed out" settle back to 0deg with a brief
 * highlight sweep, like a hand smoothing the crease.
 *
 * Respects prefers-reduced-motion by falling back to a plain crossfade
 * with no rotation, no shadow animation, and no sweep.
 *
 * Returns a Promise that resolves once the panel has fully settled.
 */
export function unfoldPanel(panel, { reducedMotion = false } = {}) {
  const shadow = panel.querySelector('.fold-shadow');
  const sweep = panel.querySelector('.highlight-sweep');
  const slot = panel.closest('.fold-slot');

  // Measure before opening: the panel renders at full height even
  // inside a collapsed slot (overflow is visible), transforms don't
  // affect offsetHeight.
  const panelHeight = panel.offsetHeight;

  panel.classList.add('is-transitioning');
  panel.classList.add('is-open');

  return new Promise((resolve) => {
    const onComplete = () => {
      panel.classList.remove('is-transitioning');
      gsap.set(panel, { clearProps: 'transform,opacity,transformPerspective' });
      if (slot) {
        slot.classList.add('is-open');
        gsap.set(slot, { clearProps: 'height' });
      }
      resolve();
    };

    if (reducedMotion) {
      if (slot) gsap.set(slot, { height: 'auto' });
      gsap.fromTo(
        panel,
        { opacity: 0 },
        { opacity: 1, duration: 0.5, ease: 'power1.out', onComplete }
      );
      return;
    }

    const tl = gsap.timeline({ onComplete });

    // Sheet grows as the paper swings down. The panel spends the first
    // stretch of the rotation folded up past vertical (casting no
    // height), so the slot's growth lags the rotation slightly.
    if (slot) {
      tl.fromTo(
        slot,
        { height: 0 },
        { height: panelHeight, duration: 0.55, ease: 'power2.inOut' },
        0.05
      );
    }

    tl.set(panel, { transformPerspective: 1800, opacity: 1 }, 0)
      // Phase 1: heavy, slow fold-open — swings past flat.
      .fromTo(
        panel,
        { rotateX: -180 },
        { rotateX: 6, duration: 0.6, ease: 'power3.out' },
        0
      )
      // Phase 2: ironed-out settle back to flat.
      .to(panel, { rotateX: 0, duration: 0.3, ease: 'power1.inOut' }, 0.6);

    if (shadow) {
      tl.fromTo(
        shadow,
        { opacity: 1 },
        { opacity: 0, duration: 0.55, ease: 'power1.out' },
        0
      );
    }

    if (sweep) {
      tl.fromTo(
        sweep,
        { xPercent: -120, opacity: 0 },
        { xPercent: 0, opacity: 0.9, duration: 0.28, ease: 'power2.out' },
        0.55
      ).to(sweep, { opacity: 0, duration: 0.25, ease: 'power1.in' }, 0.8);
    }
  });
}

/**
 * Soft, slow wash of paper texture rising up into the still-plaintext
 * splash on the first pull, so the page reads as one sheet.
 */
export function bleedSplashTexture(splashPanel) {
  splashPanel.classList.add('has-bled');
}
