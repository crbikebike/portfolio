/* pant.js — drives Claude's panting in irregular bursts.
   CSS holds him mouth-shut; each burst is a Web Animation of 3-5 pants,
   then a random rest. Randomness is why this isn't pure CSS. */

const PANTS_MIN = 3;
const PANTS_MAX = 5;
const HALF_MIN = 320; // ms for one open (or one retract)
const HALF_MAX = 430;
const REST_MIN = 1800; // ms mouth stays shut between bursts
const REST_MAX = 5200;

const SHUT = 0.06;
const MID = 0.78; // between pants the mouth only eases back a quarter
const OPEN = 1;

function randBetween(min, max) {
  return min + Math.random() * (max - min);
}

function randInt(min, max) {
  return Math.floor(randBetween(min, max + 1));
}

// shut -> open -> partial retract -> open ... -> shut
function levels(pants, shut, mid, open) {
  const out = [shut];
  for (let i = 0; i < pants; i++) {
    out.push(open);
    if (i < pants - 1) out.push(mid);
  }
  out.push(shut);
  return out;
}

function burst(mouth, tongue) {
  const pants = randInt(PANTS_MIN, PANTS_MAX);
  const half = randBetween(HALF_MIN, HALF_MAX);

  const jaw = levels(pants, SHUT, MID, OPEN);
  const lick = levels(pants, SHUT, MID - 0.03, OPEN);
  const lift = levels(pants, -1, 1, 2);

  // Easing lives on each keyframe so every segment eases; the effect itself is linear.
  const timing = { duration: half * (jaw.length - 1), easing: 'linear' };

  mouth.animate(
    jaw.map((v) => ({ transform: `scaleY(${v})`, easing: 'ease-in-out' })),
    timing,
  );

  return tongue.animate(
    lick.map((v, i) => ({
      transform: `scaleY(${v}) translateY(${lift[i]}px)`,
      easing: 'ease-in-out',
    })),
    timing,
  ).finished;
}

export function initPant(root = document) {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const mouth = root.querySelector('.dog-mouth');
  const tongue = root.querySelector('.dog-tongue');
  if (!mouth || !tongue || typeof mouth.animate !== 'function') return;

  async function loop() {
    // Stagger the very first burst so he doesn't start the instant the page loads.
    await new Promise((r) => setTimeout(r, randBetween(400, 1600)));
    for (;;) {
      await burst(mouth, tongue);
      await new Promise((r) => setTimeout(r, randBetween(REST_MIN, REST_MAX)));
    }
  }

  loop();
}
