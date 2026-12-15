import math, random

import os
SCRATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scratch')
os.makedirs(SCRATCH, exist_ok=True)
def out(name):
    return os.path.join(SCRATCH, name)
random.seed(61)

TONES = ["#fdfbf6", "#fdfbf6", "#f8f5ec", "#f8f5ec", "#f1ece0", "#e9e3d3"]
TAN   = ["#eadec6", "#e4d6ba", "#efe5d1"]
DARK, DARKER = "#4c4f57", "#42454d"

BODY = ("M438 508 Q420 470 428 428 Q436 386 472 362 Q500 344 528 348 "
        "Q560 352 576 380 Q590 404 588 440 L590 508 Q560 518 512 518 Q464 518 438 508 Z")

def f(v): return f"{v:.1f}"

def lock(x, y, length, width, curve, col, indent='        '):
    pts = []
    N = 12
    for k in range(N + 1):
        t = k / N
        px = x + curve * (t ** 1.7); py = y + length * t
        w = width * (math.sin(math.pi * t) ** 0.62) / 2
        pts.append((px, py, w))
    ring = [(px - w, py) for px, py, w in pts] + [(px + w, py) for px, py, w in pts][::-1]
    d = "M" + f(ring[0][0]) + " " + f(ring[0][1])
    for px, py in ring[1:]:
        d += f" L{f(px)} {f(py)}"
    return f'{indent}<path d="{d} Z" fill="{col}"/>'

CX = 524
def half_w(y):
    u = (y - 336) / 182.0
    return max(14 + 29 * math.sin(math.pi * min(max(u, 0), 1) ** 0.72), 12)

def band(grow, phase, amp=2.4):
    """Bib outline grown/shrunk by `grow`, with a furry wobble on the edge."""
    ring, y = [], 336.0
    while y <= 518:
        w = half_w(y) + grow
        j = math.sin(y * 0.33 + phase) * amp + math.sin(y * 0.71 + phase) * amp * 0.55
        ring.append((CX + w + j, y)); y += 8
    y = 518.0
    while y >= 336:
        w = half_w(y) + grow
        j = math.sin(y * 0.31 + phase + 1.7) * amp + math.sin(y * 0.67 + phase) * amp * 0.55
        ring.append((CX - w + j, y)); y -= 8
    d = "M" + f(ring[0][0]) + " " + f(ring[0][1])
    for px, py in ring[1:]:
        d += f" L{f(px)} {f(py)}"
    return d + " Z"

# stepped blend: dark coat -> three greys -> white chest
BANDS = [(11, "#63666e", 0.0), (6, "#8b8f97", 1.3), (1.5, "#b9bcbe", 2.6), (-3, "#dcd7ca", 3.9)]
band_paths = [f'      <path d="{band(g, p)}" fill="{c}"/>' for g, c, p in BANDS]
core = band(-7.5, 5.2)

locks = []
spots = sorted(random.uniform(342, 480) for _ in range(70))
for yy in spots:
    h = half_w(yy) - 8
    xx = CX + random.uniform(-h, h)
    locks.append(lock(xx, yy, random.uniform(44, 84), random.uniform(12, 22),
                      (xx - CX) * 0.2 + random.uniform(-4, 4), random.choice(TONES)))
for _ in range(10):
    locks.append(lock(502 + random.uniform(-13, 12), random.uniform(410, 468),
                      random.uniform(38, 62), random.uniform(12, 19),
                      random.uniform(-4, 4), random.choice(TAN)))

body = f'''    <!-- body: dark back and sides -->
    <path d="{BODY}" fill="{DARK}"/>
    <path d="M470 366 Q500 344 528 348 Q560 352 576 380 Q586 400 588 424
             Q556 402 522 400 Q486 400 458 416 Q460 388 470 366 Z" fill="{DARKER}"/>

    <!-- chest: dark steps up through grey into white, each edge furry -->
    <g clip-path="url(#bodyclip)">
{chr(10).join(band_paths)}
      <path d="{core}" fill="#f7f4ec"/>
      <g clip-path="url(#coreclip)">
{chr(10).join(locks)}
      </g>
    </g>
    <!-- crease between the front legs -->
    <path d="M526 452 Q524 482 527 508" stroke="#ded5c0" stroke-width="4.5" fill="none" stroke-linecap="round" opacity="0.85"/>

    <!-- front paws; dog's right (screen left) carries the brown tinge -->
    <ellipse cx="503" cy="510" rx="22" ry="11" fill="#e9dcc2"/>
    <ellipse cx="549" cy="510" rx="22" ry="11" fill="#f8f4eb"/>

'''

defs = f'''    <clipPath id="bodyclip">
      <path d="{BODY}"/>
    </clipPath>
    <clipPath id="coreclip">
      <path d="{core}"/>
    </clipPath>
'''
open(out('body_out.txt'),'w').write(body)
open(out('defs_out.txt'),'w').write(defs)
print("bands", len(band_paths), "locks", len(locks))
