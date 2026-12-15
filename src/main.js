import './styles/base.css';
import './styles/paper.css';
import './styles/fold.css';

import { unfoldPanel, bleedSplashTexture } from './fold.js';
import { initBoil } from './boil.js';
import { initPant } from './pant.js';
import { initWag } from './wag.js';

function reducedMotion() {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
}

function readyEarFor(panelId) {
  const panel = document.getElementById(panelId);
  if (!panel) return;
  const ear = panel.querySelector('.dog-ear');
  if (ear) ear.classList.add('ear-ready');
}

function consumeEar(button) {
  button.classList.add('is-consumed');
  button.classList.remove('ear-ready');
}

function gentleScrollIntoView(panel) {
  panel.scrollIntoView({ behavior: reducedMotion() ? 'auto' : 'smooth', block: 'start' });
}

async function handleFoldTrigger(button) {
  if (button.dataset.busy === 'true') return;

  const targetId = button.getAttribute('data-target');
  const targetPanel = document.getElementById(targetId);
  if (!targetPanel || targetPanel.classList.contains('is-open')) return;

  button.dataset.busy = 'true';
  consumeEar(button);

  const sourcePanel = button.closest('.panel');
  if (sourcePanel && sourcePanel.id === 'panel-splash') {
    bleedSplashTexture(sourcePanel);
  }

  await unfoldPanel(targetPanel, { reducedMotion: reducedMotion() });

  gentleScrollIntoView(targetPanel);

  // The just-opened panel carries the ear for the next pull.
  readyEarFor(targetId);
}

// Recruiter shortcut: open every remaining panel in a quick cascade
// (crossfade, not the slow fold) and land on the first one.
async function openAll(trigger) {
  trigger.disabled = true;
  const ears = [...document.querySelectorAll('[data-fold-trigger]')];
  const splash = document.getElementById('panel-splash');
  if (splash) bleedSplashTexture(splash);

  for (const ear of ears) {
    const target = document.getElementById(ear.getAttribute('data-target'));
    ear.dataset.busy = 'true';
    consumeEar(ear);
    if (target && !target.classList.contains('is-open')) {
      await unfoldPanel(target, { reducedMotion: true });
    }
  }

  const first = document.getElementById('panel-who');
  if (first) gentleScrollIntoView(first);
}

function init() {
  document.querySelectorAll('[data-fold-trigger]').forEach((button) => {
    button.addEventListener('click', () => handleFoldTrigger(button));
  });

  const openAllButton = document.querySelector('[data-open-all]');
  if (openAllButton) {
    openAllButton.addEventListener('click', () => openAll(openAllButton));
  }

  initBoil();
  initPant();
  initWag();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
