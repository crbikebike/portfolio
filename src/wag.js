/* wag.js — drives Claude's tail in irregular bursts, the same way pant.js
   drives his mouth. CSS leaves the tail at rest; each burst is a Web Animation
   of 3-6 swings, then a random pause. */

const WAGS_MIN = 3;
const WAGS_MAX = 6;
const SWING_MIN = 240; // ms for one swing (one direction)
const SWING_MAX = 380;
const REST_MIN = 1500; // ms the tail hangs still between bursts
const REST_MAX = 6000;

const LEFT = -7;   // degrees
const RIGHT = 9;

function randBetween(min, max) {
  return min + Math.random() * (max - min);
}

function randInt(min, max) {
  return Math.floor(randBetween(min, max + 1));
}

// rest -> left -> right -> left ... -> rest, each swing slightly uneven
function swings(count) {
  const out = [0];
  for (let i = 0; i < count; i++) {
    out.push(LEFT * randBetween(0.78, 1.15));
    out.push(RIGHT * randBetween(0.78, 1.15));
  }
  out.push(0);
  return out;
}

function burst(tail) {
  const angles = swings(randInt(WAGS_MIN, WAGS_MAX));
  const swing = randBetween(SWING_MIN, SWING_MAX);

  return tail.animate(
    angles.map((deg) => ({ transform: `rotate(${deg.toFixed(2)}deg)`, easing: 'ease-in-out' })),
    { duration: swing * (angles.length - 1), easing: 'linear' },
  ).finished;
}

export function initWag(root = document) {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const tail = root.querySelector('.dog-tail');
  if (!tail || typeof tail.animate !== 'function') return;

  async function loop() {
    // offset from the pant so the two rhythms don't lock together
    await new Promise((r) => setTimeout(r, randBetween(200, 2400)));
    for (;;) {
      await burst(tail);
      await new Promise((r) => setTimeout(r, randBetween(REST_MIN, REST_MAX)));
    }
  }

  loop();
}
