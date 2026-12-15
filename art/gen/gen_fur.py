import math, random

import os
SCRATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scratch')
os.makedirs(SCRATCH, exist_ok=True)
def out(name):
    return os.path.join(SCRATCH, name)

random.seed(23)

DARK  = "#4b4e56"
MID   = "#868a92"
LIGHT = "#bfc4cb"
CREAM = "#efece3"

def f(v):
    return f"{v:.1f}"

# ---------- generic helpers ----------
def catmull(pts, samples=140):
    """Smooth curve through pts. Returns densely sampled points."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    segs = len(p) - 3
    for s in range(segs):
        p0, p1, p2, p3 = p[s], p[s + 1], p[s + 2], p[s + 3]
        for k in range(samples // segs):
            t = k / (samples // segs)
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out

def frame(curve, u):
    """Point and unit normal at parameter u along a sampled curve."""
    i = min(int(u * (len(curve) - 1)), len(curve) - 2)
    x, y = curve[i]
    dx = curve[i + 1][0] - curve[i][0]
    dy = curve[i + 1][1] - curve[i][1]
    L = math.hypot(dx, dy) or 1
    return x, y, -dy / L, dx / L

def taper_path(points, w0, w1=0.5):
    n = len(points) - 1
    left, right = [], []
    for i, (x, y) in enumerate(points):
        t = i / n
        px, py = points[max(i - 1, 0)]
        qx, qy = points[min(i + 1, n)]
        dx, dy = qx - px, qy - py
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = (w0 * (math.sin(math.pi * min(t * 1.15, 1.0)) ** 0.55) + w1) / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    pts = left + right[::-1]
    d = "M" + f(pts[0][0]) + " " + f(pts[0][1])
    for x, y in pts[1:]:
        d += f" L{f(x)} {f(y)}"
    return d + " Z"

def poly(points, close=True):
    d = "M" + f(points[0][0]) + " " + f(points[0][1])
    for x, y in points[1:]:
        d += f" L{f(x)} {f(y)}"
    return d + (" Z" if close else "")

# ---------- TAIL: a solid hook curling up over the back ----------
SPINE = [(456, 486), (428, 478), (410, 460), (403, 438), (408, 416), (424, 402), (446, 400), (462, 410)]
curve = catmull(SPINE)

def half_w(u):
    # thick at the rump, a little narrower at the curled tip
    return 24 * (1 - 0.60 * u ** 1.5)

tail = []
# solid base so no background shows between strands
edge = []
for k in range(61):
    u = k / 60
    x, y, nx, ny = frame(curve, u)
    edge.append((x + nx * (half_w(u) - 7), y + ny * (half_w(u) - 7)))
for k in range(60, -1, -1):
    u = k / 60
    x, y, nx, ny = frame(curve, u)
    edge.append((x - nx * (half_w(u) - 7), y - ny * (half_w(u) - 7)))
tail.append(f'      <path d="{poly(edge)}" fill="{DARK}"/>')
tail.append('      <g>')

STRANDS = 96
for i in range(STRANDS):
    # bias strands toward the middle so the fringe stays sparse
    sgn = random.choice([-1, 1])
    off0 = sgn * (random.random() ** 1.35) * 1.22
    edge_strand = abs(off0) > 0.72
    if edge_strand:
        # outer strands: thin, short, splayed so background shows between them
        off1 = off0 * random.uniform(1.25, 2.1) + random.uniform(-0.4, 0.4)
        u0 = random.uniform(0.0, 0.7)
        u1 = min(u0 + random.uniform(0.18, 0.46), 1.0)
        w0 = random.uniform(1.8, 3.6)
    else:
        off1 = off0 * random.uniform(1.05, 1.5) + random.uniform(-0.2, 0.2)
        u0 = random.uniform(0.0, 0.55)
        u1 = min(u0 + random.uniform(0.32, 0.6), 1.0)
        w0 = random.uniform(3.8, 6.4)
    pts = []
    N = 14
    for k in range(N + 1):
        s = k / N
        u = u0 + (u1 - u0) * s
        o = off0 + (off1 - off0) * s
        x, y, nx, ny = frame(curve, u)
        w = half_w(u)
        pts.append((x + nx * o * w, y + ny * o * w))
    # outer edge and tips run silver/cream; the body of the tail stays dark
    a = max(abs(off0), abs(off1))
    if a > 1.25:
        col = random.choice([LIGHT, CREAM, CREAM])
    elif a > 0.95:
        col = random.choice([MID, LIGHT, LIGHT])
    elif a > 0.55:
        col = random.choice([DARK, MID, MID])
    else:
        col = random.choice([DARK, DARK, MID])
    tail.append(f'        <path d="{taper_path(pts, w0)}" fill="{col}"/>')
tail.append('      </g>')

# ---------- EARS ----------
def ear(side):
    hx, by = 531, 214
    spine = [(hx + side * 54, by + 2), (hx + side * 72, by + 36),
             (hx + side * 74, by + 72), (hx + side * 60, by + 102)]
    c = catmull(spine)
    def hw(u):
        return 19 - 6 * u ** 1.5
    out = []
    edge = []
    for k in range(41):
        u = k / 40
        x, y, nx, ny = frame(c, u)
        edge.append((x + nx * (hw(u) - 3), y + ny * (hw(u) - 3)))
    for k in range(40, -1, -1):
        u = k / 40
        x, y, nx, ny = frame(c, u)
        edge.append((x - nx * (hw(u) - 3), y - ny * (hw(u) - 3)))
    out.append(f'      <path d="{poly(edge)}" fill="{DARK}"/>')
    out.append('      <g>')
    N = 26
    for i in range(N):
        off0 = random.uniform(-1.05, 1.05)
        off1 = off0 * random.uniform(1.1, 1.6) + random.uniform(-0.2, 0.3)
        u0 = random.uniform(0.0, 0.42)
        u1 = min(u0 + random.uniform(0.45, 0.72), 1.0)
        pts = []
        M = 14
        for k in range(M + 1):
            s = k / M
            u = u0 + (u1 - u0) * s
            o = off0 + (off1 - off0) * s
            x, y, nx, ny = frame(c, u)
            pts.append((x + nx * o * hw(u), y + ny * o * hw(u)))
        a = max(abs(off0), abs(off1))
        if a > 1.25:
            col = random.choice([LIGHT, CREAM])
        elif a > 0.95:
            col = random.choice([MID, LIGHT, CREAM])
        elif a > 0.5:
            col = random.choice([DARK, MID, MID])
        else:
            col = random.choice([DARK, DARK, MID])
        out.append(f'        <path d="{taper_path(pts, random.uniform(3.4, 6.0))}" fill="{col}"/>')
    out.append('      </g>')
    return out

with open(out('fur_out.txt'), 'w') as fh:
    fh.write("=== TAIL ===\n" + "\n".join(tail))
    fh.write("\n=== EAR LEFT ===\n" + "\n".join(ear(-1)))
    fh.write("\n=== EAR RIGHT ===\n" + "\n".join(ear(1)))
    fh.write("\n=== END ===\n")
print("done")
