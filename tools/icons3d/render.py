"""Step 2: the shapes become soft solid bodies, one on the other, lit from the upper left: python3 tools/icons3d/render.py IN OUT [names]"""
import pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
U = 56.0; BALL = set()
def solid(d, ball=False):
    P = sorted(d.glob('*.png')); N = Image.open(P[0]).width; s = N / U; h = np.zeros((N, N)); col = np.zeros((N, N, 3)); own = np.zeros((N, N), bool); lo = np.zeros((N, N))
    for f in P:
        a = np.asarray(Image.open(f)).astype(float) / 255; m = a[..., 3] > .45
        if m.sum() < 12: continue
        c = np.median(a[m][:, :3], 0); e = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] / s; top = e.max(); under = h[m]; base = np.percentile(under, 92) if (under > 0).mean() > .25 else 0
        t, r = (1.15, .9) if base else (6.2, 2.1)
        if not base and top < 2.6: t = 3.4 + top * .5
        r = min(r, max(top, .3)); q = np.clip(e / r, 0, 1); g = nd.gaussian_filter(e, min(2.2, top * .35) * s); z = base + t - r + r * np.sqrt(1 - (1 - q) ** 2) + min(1.9, top * .16) * (1 - (1 - np.clip(g / max(g.max(), 1e-6), 0, 1)) ** 2) # an even dome without creases
        if ball: z = 4 + 15 * np.sqrt(np.clip(1 - (1 - np.clip(e / top, 0, 1)) ** 2, 0, 1)) if not base else h + .9 * np.sqrt(1 - (1 - q) ** 2)
        if top < 4.2 and abs(m.sum() / s / s / (np.pi * top * top) - 1) < .12: # a small round one is a ball and not a post
            w = top * np.sqrt(np.clip(1 - (1 - np.clip(e / top, 0, 1)) ** 2, 0, 1)); z = max(base + .2, 5) + w; lo = np.where(m & (h == 0), z - 2 * w, lo)
        h = np.where(m, z, h); col[m] = c; own |= m
    i = nd.distance_transform_edt(~own, return_distances=False, return_indices=True); return h, lo, col[i[0], i[1]], own, s
def render(d, M=336):
    h, lo, col, own, s = solid(d, d.name in BALL); N = len(h); hs = nd.gaussian_filter(h, .34 * s); gy, gx = np.gradient(hs); gx *= s; gy *= s # slope without unit
    zt = h.max(); kx, ky = .30, .36; X, Y = np.meshgrid(*[np.linspace(0, U, M, endpoint=False) + U / M / 2] * 2); k = 1 / .9; cx, cy = kx * zt / 2, -ky * zt / 2; X = (X - 28) * k + 28 - cx; Y = (Y - 28) * k + 28 - cy
    look = lambda F, x, y, o=1: nd.map_coordinates(F, [y * s - .5, x * s - .5], order=o, mode='constant')
    Z = np.full((M, M), -1.0); n = 150
    for z in np.linspace(zt, 0.02, n):
        t = Z < 0; x, y = X + z * kx, Y - z * ky; hit = t & (look(h, x, y) > z) & (look(lo, x, y) <= z); Z[hit] = z
    hit = Z >= 0; z = np.maximum(Z, 0); x, y = X + z * kx, Y - z * ky; x1, y1 = x, y
    nx, ny = -look(gx, x, y), -look(gy, x, y); l = np.sqrt(nx ** 2 + ny ** 2 + 1); nx, ny, nz = nx / l, ny / l, 1 / l
    c = np.stack([look(col[..., j], x, y, 0) for j in range(3)], -1) ** 2.2
    def light(v): v = np.array(v, float); return v / np.linalg.norm(v)
    K = light((-.5, -.75, 1.0)); V = light((-kx, ky, 1)); H = light(K + V); dot = lambda v: nx * v[0] + ny * v[1] + nz * v[2]
    sh = np.ones((M, M)); 
    for a in np.linspace(.35, 9, 26): # soft shadow of one part on another
        q = look(h, x + K[0] / K[2] * a, y + K[1] / K[2] * a) - (z + a); sh = np.minimum(sh, 1 - np.clip(q * 1.1 / (1 + a * .25), 0, 1))
    sh = nd.gaussian_filter(sh, 1.6); ao = np.clip(1 - .075 * np.maximum(0, look(nd.gaussian_filter(h, 2.2 * s), x, y) - z + .2), .45, 1)
    dif = np.clip(dot(K) * .8 + .2, 0, 1); sky = .5 - .5 * ny; lit = (.95 * dif * (.35 + .65 * sh))[..., None] * np.array([1.05, 1, .95]) + (.42 * ao * (.45 + .55 * sky))[..., None] * np.array([.86, .95, 1.16]); rim = np.clip(1 - dot(V), 0, 1) ** 3
    o = c * lit; sp = np.clip(dot(H), 0, 1); o += ((.38 * sp ** 46 + .10 * sp ** 9) * sh)[..., None] + (rim * .10 * sky)[..., None]
    o = np.clip(o, 0, None); o = (o * (1 + o * .08) / (1 + o * .22)) ** (1 / 2.2); g = o.mean(-1, keepdims=True); o = np.clip(g + (o - g) * 1.14, 0, 1)
    al = hit.astype(float); S = nd.gaussian_filter(np.roll(al, (int(.035 * M), int(.02 * M)), (0, 1)), .03 * M) * .5; A = al + S * (1 - al); C = np.where(hit[..., None], o, np.array([.01, .02, .09])); P = C * np.where(hit, 1, S)[..., None]
    im = np.concatenate([P, A[..., None]], -1); im = im.reshape(M // 2, 2, M // 2, 2, 4).mean((1, 3)); im[..., :3] /= np.maximum(im[..., 3:], 1e-4); return Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('uint8'))
if __name__ == '__main__':
    I, O = map(pathlib.Path, sys.argv[1:3]); O.mkdir(exist_ok=True); W = sys.argv[3:] or [d.name for d in I.iterdir() if d.is_dir()]
    import json; M = json.loads((I / 'map.json').read_text()); BALL |= {M[k] for k in ('e:🌍', 'e:🌐') if k in M}
    from multiprocessing import Pool
    global_job = [(I / w, O / f'{w}.webp') for w in W]
    def job(t): render(t[0]).save(t[1], quality=86, method=6)
    with Pool(2) as p: p.map(job, global_job)
