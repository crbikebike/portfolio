import './styles/base.css';
import './styles/paper.css';

import { initPant } from './pant.js';
import { initWag } from './wag.js';

function init() {
  initPant();
  initWag();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
