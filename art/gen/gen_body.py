"""Builds Claude's body block: silhouette with shoulder/waist/hips, visible
haunches, and the stepped chest blend. Prints the SVG body block and the defs."""
import math, random

import os
SCRATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scratch')
os.makedirs(SCRATCH, exist_ok=True)
def out(name):
    return os.path.join(SCRATCH, name)
random.seed(71)

DARK    = "#4c4f57"   # coat
DARKER  = "#42454d"   # back / shoulder cap
HAUNCH  = "#646974"
HAUNCH_RIM = "#767b85"   # thigh mass, lifted so it separates from the torso
CREASE  = "#383b42"
TONES   = ["#fdfbf6", "#fdfbf6", "#f8f5ec", "#f8f5ec", "#f1ece0", "#e9e3d3"]
TAN     = ["#eadec6", "#e4d6ba", "#efe5d1"]

def f(v): return f"{v:.1f}"

# ---------- silhouette from a half-width profile ----------
CX = 524
# (y, half-width): narrow at the collar, shoulder bulge, waist tuck, hips flare
PROFILE = [(344, 42), (366, 54), (390, 61), (412, 60),
           (436, 58), (456, 64), (476, 74), (496, 80), (514, 79)]

def hw_body(y):
    if y <= PROFILE[0][0]: return PROFILE[0][1]
    if y >= PROFILE[-1][0]: return PROFILE[-1][1]
    for i in range(len(PROFILE) - 1):
        y0, w0 = PROFILE[i]; y1, w1 = PROFILE[i + 1]
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)          # smoothstep, no corners
            return w0 + (w1 - w0) * t
    return PROFILE[-1][1]

def silhouette():
    ring, y = [], 344.0
    while y <= 516:
        ring.append((CX + hw_body(y), y)); y += 4
    ring.append((CX + hw_body(516), 517))
    y = 516.0
    while y >= 344:
        ring.append((CX - hw_body(y), y)); y -= 4
    d = "M" + f(ring[0][0]) + " " + f(ring[0][1])
    for px, py in ring[1:]:
        d += f" L{f(px)} {f(py)}"
    return d + " Z"

BODY = silhouette()

# ---------- chest blend (stepped bands, irregular edges) ----------
def hw_bib(y):
    u = (y - 340) / 178.0
    u = min(max(u, 0), 1)
    w = 15 + 31 * math.sin(math.pi * u ** 0.68)
    if y > 452:                      # narrow between the back legs
        w -= (y - 452) * 0.28
    return max(w, 10)

def jseries(n, amp, seed):
    """Smoothed random walk — irregular like fur, not a repeating wave."""
    rnd = random.Random(seed)
    raw = [rnd.uniform(-amp, amp) for _ in range(n)]
    out = []
    for i in range(n):
        win = raw[max(0, i - 2):i + 3]
        out.append(sum(win) / len(win))
    return out

def band(grow, seed, amp=4.2):
    ys = []
    y = 340.0
    while y <= 516:
        ys.append(y); y += 7
    jr = jseries(len(ys), amp, seed)
    jl = jseries(len(ys), amp, seed + 991)
    ring = [(CX + hw_bib(yy) + grow + jr[i], yy) for i, yy in enumerate(ys)]
    ring += [(CX - hw_bib(yy) - grow + jl[i], yy) for i, yy in reversed(list(enumerate(ys)))]
    d = "M" + f(ring[0][0]) + " " + f(ring[0][1])
    for px, py in ring[1:]:
        d += f" L{f(px)} {f(py)}"
    return d + " Z"

BANDS = [(9, "#6d7078", 11), (3.5, "#9ea2a9", 29), (-2, "#c9cbc7", 47)]
bands = [f'      <path d="{band(g, s)}" fill="{c}"/>' for g, c, s in BANDS]
CORE = band(-6.5, 63)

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

locks = []
for yy in sorted(random.uniform(342, 474) for _ in range(38)):
    h = hw_bib(yy) - 8
    xx = CX + random.uniform(-h, h)
    locks.append(lock(xx, yy, random.uniform(22, 98), random.uniform(6, 34),
                      random.uniform(-13, 13), random.choice(TONES)))
for _ in range(10):
    locks.append(lock(504 + random.uniform(-12, 11), random.uniform(412, 466),
                      random.uniform(36, 60), random.uniform(11, 18),
                      random.uniform(-4, 4), random.choice(TAN)))

# ---------- haunches: folded back legs ----------
def haunch(side):
    """Folded thigh that BREAKS the torso outline at hip height, so the sitting
       pose reads from the silhouette alone. Drawn unclipped on purpose."""
    hx = CX + side * 52
    thigh = (f'M{f(hx - side*10)} {f(432)} '
             f'C{f(hx + side*20)} {f(436)} {f(hx + side*32)} {f(456)} {f(hx + side*33)} {f(482)} '
             f'C{f(hx + side*34)} {f(500)} {f(hx + side*24)} {f(512)} {f(hx + side*6)} {f(513)} '
             f'C{f(hx - side*12)} {f(513)} {f(hx - side*22)} {f(502)} {f(hx - side*23)} {f(480)} '
             f'C{f(hx - side*24)} {f(458)} {f(hx - side*20)} {f(438)} {f(hx - side*10)} {f(434)} Z')
    # seam where the thigh overlaps the torso
    seam = (f'M{f(hx - side*22)} {f(444)} '
            f'C{f(hx - side*29)} {f(466)} {f(hx - side*28)} {f(496)} {f(hx - side*16)} {f(514)}')
    return (f'    <path d="{thigh}" fill="{HAUNCH}"/>\n'
            f'    <path d="{seam}" stroke="{CREASE}" stroke-width="4" fill="none" stroke-linecap="round"/>\n'
            f'    <path d="{seam}" stroke="{HAUNCH_RIM}" stroke-width="1.8" fill="none" '
            f'stroke-linecap="round" opacity="0.5" transform="translate({-side*3.5} 0)"/>')

def rear_foot(side):
    """Back foot angled forward out of the folded thigh."""
    fx = CX + side * 76
    body_ = (f'M{f(fx - side*20)} {f(502)} '
             f'C{f(fx + side*2)} {f(498)} {f(fx + side*18)} {f(503)} {f(fx + side*19)} {f(511)} '
             f'C{f(fx + side*19)} {f(518)} {f(fx + side*2)} {f(521)} {f(fx - side*20)} {f(519)} '
             f'C{f(fx - side*30)} {f(517)} {f(fx - side*30)} {f(504)} {f(fx - side*20)} {f(502)} Z')
    toes = ''.join(
        f'    <path d="M{f(fx + side*(2 + k*8))} {f(506)} L{f(fx + side*(2 + k*8))} {f(517)}" '
        f'stroke="#c9bfa6" stroke-width="2.2" opacity="0.9" stroke-linecap="round"/>\n'
        for k in range(2))
    return (f'    <path d="{body_}" fill="#f1ebdc"/>\n'
            f'    <path d="{body_}" fill="none" stroke="#d8cfb9" stroke-width="2"/>\n'
            f'{toes}')

def front_leg(side, fill='#f7f4ec'):
    """Tapered column from the chest down to the paw, so paws terminate a limb."""
    lx = CX + side * 25
    col = (f'M{f(lx - side*17)} {f(424)} '
           f'C{f(lx - side*17)} {f(462)} {f(lx - side*16)} {f(492)} {f(lx - side*14)} {f(508)} '
           f'L{f(lx + side*13)} {f(508)} '
           f'C{f(lx + side*15)} {f(492)} {f(lx + side*18)} {f(462)} {f(lx + side*16)} {f(424)} Z')
    edge = (f'M{f(lx - side*15)} {f(440)} C{f(lx - side*17)} {f(468)} {f(lx - side*16)} {f(494)} '
            f'{f(lx - side*14)} {f(506)}')
    return (f'    <path d="{col}" fill="{fill}"/>\n'
            f'    <path d="{edge}" stroke="#cfc7b4" stroke-width="3.2" fill="none" stroke-linecap="round"/>')

body = f'''    <!-- body: shoulder, waist tuck, hips -->
    <path d="{BODY}" fill="{DARK}"/>
    <!-- flat dark cap over the back and shoulders -->
    <path d="M478 372 Q500 348 524 346 Q548 348 570 372 Q578 392 576 414
             Q548 396 524 394 Q498 394 472 412 Q470 390 478 372 Z" fill="{DARKER}"/>

    <!-- folded back legs, breaking the torso outline at the hips -->
{haunch(-1)}
{haunch(1)}

    <!-- chest: dark steps up through grey into white -->
    <g clip-path="url(#bodyclip)">
{chr(10).join(bands)}
      <path d="{CORE}" fill="#f7f4ec"/>
      <g clip-path="url(#coreclip)">
{chr(10).join(locks)}
      </g>
    </g>

    <!-- back feet -->
{rear_foot(-1)}{rear_foot(1)}
    <!-- front legs -->
{front_leg(-1, '#eee1c9')}
{front_leg(1)}
    <path d="M525 448 Q523 480 526 508" stroke="#b9b1a0" stroke-width="4.5" fill="none" stroke-linecap="round" opacity="0.7"/>

    <!-- front paws; dog's right (screen left) carries the brown tinge -->
    <ellipse cx="499" cy="510" rx="23" ry="11" fill="#e5d6b8"/>
    <ellipse cx="550" cy="510" rx="23" ry="11" fill="#f8f4eb"/>

'''

defs = f'''    <clipPath id="bodyclip">
      <path d="{BODY}"/>
    </clipPath>
    <clipPath id="coreclip">
      <path d="{CORE}"/>
    </clipPath>
'''
open(out('body_out.txt'), 'w').write(body)
open(out('defs_out.txt'), 'w').write(defs)
print("bands", len(bands), "locks", len(locks))
