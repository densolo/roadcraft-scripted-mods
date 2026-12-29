"""Writes the film camera's script (prop_film_camera.ssc) from a list of shots, see example_shots.json.
  python film_shots.py <shots.json> [--out <folder for the pictures>]
"film": {"shots": [{"name": "tine", "car": "forklift", "p": [[5, .6, 1.25], [8.3, .95, 2.3]], "a": [3.7, .6, .3], "b": [4.7, .55, 0], "f": 42, "d": 2.7}]}
Points as in the storyboard: metres from the vehicle's middle, [ahead, up from the ground, to its right]. p = 1 to 3 points of the path, a and b = what it looks at first and last, f = degrees across, d = seconds.
"circle": [from, to] degrees instead of a second point: around a, so a = [metres ahead of the middle, ...] is the centre: ahead of the middle the attachment stays in the picture and the camera comes closer to the rear at the end. "free": from this part of the shot on (0 to 1) the vehicle may be cut. "slow": game speed while filming (.1). "hold": seconds of standing still at both ends.
Every shot is checked: the whole vehicle with its attachment must stay in the 16:9 picture with a margin of 5 % ("CUT" = it does not). "detail": true leaves a close-up out of the check.
"box" of a vehicle: [behind its own point, ahead of it with attachment, half width, height]; without it from "size" and "back", 3.3 m high. The box is a bit larger than the vehicle.
"ground": height of the ground on your map in metres. "vehicles": where they stand, x and z of the map, "turn" in degrees. Not part of a mod."""
import json, math, sys
from pathlib import Path
here = Path(__file__).parent; plan = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')); film = plan['film']; FPS = film.get('fps', 30)
out = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else here / 'pictures' / Path(sys.argv[1]).stem
cars = {c['label']: c for c in plan['vehicles']}; GROUND = film['ground']
def world(q, c):
    t = math.radians(c.get('turn', 0)); f, r = (math.sin(t), math.cos(t)), (-math.cos(t), math.sin(t)); s = c.get('middle', 0)      # "middle": metres from the vehicle's own point to its middle
    return (c['at'][0] + f[0] * (q[0] + s) + r[0] * q[2], GROUND + q[1], c['at'][1] + f[1] * (q[0] + s) + r[1] * q[2])
v = lambda q: 'V3Create(' + ', '.join(f'{x:.3f}' for x in q) + ')'
def seen(at, look, wide, pts):      # largest distance from the middle of the picture, 1 = the edge, across and up
    d = [q - p for p, q in zip(at, look)]; n = math.hypot(*d); d = [x / n for x in d]; n = math.hypot(d[0], d[2]); r = (d[2] / n, 0, -d[0] / n); u = (r[1] * d[2] - r[2] * d[1], r[2] * d[0] - r[0] * d[2], r[0] * d[1] - r[1] * d[0]); u = [-x if u[1] < 0 else x for x in u]
    t = math.tan(math.radians(wide / 2)); dot = lambda a, b: sum(x * y for x, y in zip(a, b)); h = v = 0
    for p in pts:
        w = [a - b for a, b in zip(p, at)]; z = dot(w, d)
        if z < .1: return 9, 9
        h, v = max(h, abs(dot(w, r)) / z / t), max(v, abs(dot(w, u)) / z / t / 9 * 16)
    return h, v
def corners(c):
    w, l = c.get('size', (3.5, 10)); back = c.get('back', l / 2); b = c.get('box', [back, l - back, w / 2, 3.3]); s = c.get('middle', 0)
    return [world((x - s, y, z), c) for x in (-b[0], b[1]) for y in (0, b[3]) for z in (-b[2], b[2])]
rows = []; cuts = 0
for i, s in enumerate(film['shots']):
    c = cars[s['car']]; p = s['p']; mid = p[1] if len(p) == 3 else [(a + b) / 2 for a, b in zip(p[0], p[-1])]; a, b = s['a'], s.get('b', s['a']); lo, hi = s.get('circle', [0, 0]); folder = out / s['name']; folder.mkdir(parents=True, exist_ok=True)
    if not s.get('detail'):
        for k in (0, .25, .5, .75, 1):
            look = world([x + (y - x) * k for x, y in zip(a, b)], c); at = world([(1 - k) ** 2 * x + 2 * k * (1 - k) * y + k * k * z for x, y, z in zip(p[0], mid, p[-1])], c)
            if hi != lo: q = math.radians(lo + (hi - lo) * k); m = world(a, c); at = world(p[0], c); x, z = at[0] - m[0], at[2] - m[2]; at = (m[0] + x * math.cos(q) + z * math.sin(q), at[1], m[2] - x * math.sin(q) + z * math.cos(q))
            ho, ve = seen(at, look, s['f'], corners(c)); bad = (ho > .91 or ve > .91) and k < s.get('free', 2); cuts += bad; print(f'  {s["name"]:10} {k:4.0%}  across {ho:.2f}  up {ve:.2f}{"  CUT" if bad else ""}')
    rows.append(f'''      {"if" if not i else "elif"} i == {i}
         folder = "{folder.resolve().as_posix()}/f_"
         p1 = {v(world(p[0], c))}
         p2 = {v(world(mid, c))}
         p3 = {v(world(p[-1], c))}
         a1 = {v(world(a, c))}
         a2 = {v(world(b, c))}
         turnFrom = {float(lo)}
         turnTo = {float(hi)}
         wide = {float(s["f"])}
         frames = {round((s["d"] + 2 * s.get("hold", .5)) * FPS)}
         still = {round(s.get("hold", .5) * FPS)}
         slow = {float(s.get("slow", .1))}''')
t = (here / 'film_camera.template.ssc').read_text(encoding='utf-8')
t = t.replace('/*SHOTS*/', '\n'.join(rows) + '\n      end').replace('/*COUNT*/', str(len(rows))).replace('/*FPS*/', str(float(FPS)))
(here / 'prop_film_camera.ssc').write_text(t, encoding='utf-8', newline='\r\n'); print(f'FILM {len(rows)} shots, {sum(round((s["d"] + 2 * s.get("hold", .5)) * FPS) for s in film["shots"])} pictures, to {out}')
print('CHECK', 'every whole vehicle is inside the picture' if not cuts else f'{cuts} places CUT')
