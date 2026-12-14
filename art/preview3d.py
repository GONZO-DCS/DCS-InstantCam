"""Software preview of the 3D camera (mirrors the PS3D shading in shader.hlsl)."""
import math
import sys
import numpy as np
from PIL import Image
import genmesh as gm

ART = sys.argv[1] if len(sys.argv) > 1 else "../pkg/body.png"


def rot(yaw, pitch, roll=0.0):
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def srgb2lin(c):
    return np.power(np.clip(c, 0, None), 2.2)


def hash3(p):
    return np.modf(np.sin(p[..., 0] * 127.1 + p[..., 1] * 311.7 + p[..., 2] * 74.7) * 43758.5453)[0] % 1.0


def vnoise(p):
    i = np.floor(p)
    f = p - i
    f = f * f * (3 - 2 * f)
    r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                r = r + w * hash3(i + np.array([dx, dy, dz]))
    return r


def render(W, H, model_R, model_t, fov_deg, bg, art, out):
    v, t = gm.build()
    P = v[:, :3] @ model_R.T + model_t          # view space (camera looks down -z)
    N = v[:, 3:6] @ model_R.T
    f = 1 / math.tan(math.radians(fov_deg) / 2)
    sx = W / 2 + (P[:, 0] / -P[:, 2]) * f * H / 2
    sy = H / 2 - (P[:, 1] / -P[:, 2]) * f * H / 2
    iw = 1 / -P[:, 2]
    zbuf = np.full((H, W), np.inf, np.float32)
    G = np.zeros((H, W, 12), np.float32)        # objpos3, normal3, uv2, mat, viewpos3
    attrs = np.concatenate([v[:, :3], N, v[:, 6:9], P], 1)
    for a, b, c in t:
        xs, ys = sx[[a, b, c]], sy[[a, b, c]]
        x0, x1 = int(max(0, math.floor(xs.min()))), int(min(W - 1, math.ceil(xs.max())))
        y0, y1 = int(max(0, math.floor(ys.min()))), int(min(H - 1, math.ceil(ys.max())))
        if x1 < x0 or y1 < y0:
            continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
        d = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
        if abs(d) < 1e-9:
            continue
        w1 = ((xx - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (yy - ys[0])) / d
        w2 = ((xs[1] - xs[0]) * (yy - ys[0]) - (xx - xs[0]) * (ys[1] - ys[0])) / d
        w0 = 1 - w1 - w2
        m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not m.any():
            continue
        q = np.stack([w0 * iw[a], w1 * iw[b], w2 * iw[c]], -1)
        qs = q.sum(-1, keepdims=True)
        q = q / qs
        z = 1 / qs[..., 0]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        m &= z < sub
        if not m.any():
            continue
        sub[m] = z[m]
        at = q[..., 0:1] * attrs[a] + q[..., 1:2] * attrs[b] + q[..., 2:3] * attrs[c]
        at[..., 8] = attrs[a, 8]  # material is flat
        G[y0:y1 + 1, x0:x1 + 1][m] = at[m]
    cov = np.isfinite(zbuf)
    col = shade(G, art, model_R)
    img = bg.copy()
    img[cov] = col[cov]
    im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    im = im.resize((W // 2, H // 2), Image.LANCZOS)
    im.save(out)
    print("saved", out)


def shade(G, art, R):
    op, n, uv, mat, vp = G[..., 0:3], G[..., 3:6], G[..., 6:8], G[..., 8], G[..., 9:12]
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    V = -vp / np.maximum(np.linalg.norm(vp, axis=-1, keepdims=True), 1e-6)
    L = np.array([-0.35, 0.75, 0.55]); L /= np.linalg.norm(L)
    up = np.array([0, 1.0, 0])
    col = np.zeros(G.shape[:2] + (3,), np.float32)

    def env(d):
        h = d @ up
        e = 0.06 + 0.75 * np.clip((h + 0.25) / 0.9, 0, 1) ** 1.5
        e = e + 0.9 * np.exp(-((h - 0.55) / 0.08) ** 2)        # soft window highlight
        return e[..., None] * np.array([0.95, 0.97, 1.0])

    ndl = np.clip((n * L).sum(-1), 0, 1)
    Hh = L + V
    Hh /= np.linalg.norm(Hh, axis=-1, keepdims=True)
    ndh = np.clip((n * Hh).sum(-1), 0, 1)
    ndv = np.clip((n * V).sum(-1), 0, 1)
    Rv = 2 * (n * V).sum(-1, keepdims=True) * n - V
    fres = 0.04 + 0.96 * (1 - ndv) ** 5

    def lit(alb, spec_k, shin):
        return alb * (0.50 + 0.65 * ndl)[..., None] + (spec_k * ndh ** shin)[..., None]

    mi = np.rint(mat).astype(int)
    # 1 body shell: grey band on top, black leatherette below, chrome strip at back edge, divider line
    y, z = op[..., 1], op[..., 2]
    grain = vnoise(op * 900.0)
    grey = lit(srgb2lin(np.array([0.60, 0.60, 0.59])) * (0.97 + 0.06 * grain)[..., None], 0.10, 30)
    lea = lit(srgb2lin(np.array([0.045, 0.045, 0.048])) * (0.6 + 0.8 * grain)[..., None], 0.05 + 0.05 * grain, 12)
    chrome_b = env(Rv) * 0.85 * srgb2lin(np.array([0.85, 0.86, 0.88])) + 0.0
    body = np.where((y > gm.BAND_Y)[..., None], grey, lea)
    divider = np.abs(y - gm.BAND_Y) < 0.0007
    body = np.where(divider[..., None], chrome_b, body)
    backstrip = z > gm.ZB - 0.0030
    body = np.where(backstrip[..., None], chrome_b, body)
    top = (n @ (R @ np.array([0, 1.0, 0]))) > 0.8  # n is in view space; R maps model->view
    slot = top & (np.abs(op[..., 0]) < 0.047) & (np.abs(z - (gm.ZB - 0.013)) < 0.0016)
    body = np.where(slot[..., None], 0.004, body)
    col = np.where((mi == 1)[..., None], body, col)
    # 2 chrome
    col = np.where((mi == 2)[..., None], chrome_b + (0.6 * ndh ** 80)[..., None], col)
    # 3 glass
    r2 = (uv ** 2).sum(-1)
    coat = np.stack([0.10 + 0.25 * uv[..., 0], 0.05 + 0.20 * r2, 0.25 - 0.1 * uv[..., 1]], -1) * 0.25
    glass = 0.006 + coat * (1 - r2)[..., None] + env(Rv) * (0.08 + fres)[..., None] * 0.6 + (1.2 * ndh ** 200)[..., None]
    glass = np.where((r2 > 0.80)[..., None] & (mi == 3)[..., None] & (r2 < 1.1)[..., None], glass * 0.4, glass)
    col = np.where((mi == 3)[..., None], glass, col)
    # 4 flash: frosted with horizontal prism ribs
    rib = 0.75 + 0.25 * np.abs(np.sin(uv[..., 1] * math.pi * 6))
    flash = lit(srgb2lin(np.array([0.86, 0.87, 0.85])) * rib[..., None], 0.3, 40)
    col = np.where((mi == 4)[..., None], flash, col)
    # 5 black plastic, 6 ribbed ring
    bp = lit(srgb2lin(np.array([0.05, 0.05, 0.052])), 0.12, 40)
    col = np.where((mi == 5)[..., None], bp, col)
    ribs = np.abs(np.sin(uv[..., 0] * math.pi * 90))
    rr = lit(srgb2lin(np.array([0.06, 0.06, 0.062])) * (0.45 + 0.9 * ribs)[..., None], 0.08 * ribs, 25)
    col = np.where((mi == 6)[..., None], rr, col)
    # 0 back artwork (premultiplied) over chrome
    h, w = art.shape[:2]
    px = np.clip((uv[..., 0] * w).astype(int), 0, w - 1)
    py = np.clip((uv[..., 1] * h).astype(int), 0, h - 1)
    a = art[py, px]
    back = srgb2lin(a[..., :3]) * a[..., 3:4] + chrome_b * (1 - a[..., 3:4])
    col = np.where((mi == 0)[..., None], back, col)
    return col


if __name__ == "__main__":
    art = np.asarray(Image.open(ART).convert("RGBA"), np.float32) / 255
    W, H = 2000, 1400
    yy = np.linspace(0, 1, H)[:, None, None]
    bg = srgb2lin(np.array([0.20, 0.22, 0.25])) * (1 - yy) + srgb2lin(np.array([0.08, 0.08, 0.09])) * yy
    bg = np.broadcast_to(bg, (H, W, 3)).copy()
    views = [
        ("cam3d_back.png", rot(math.radians(-28), math.radians(14)), 0.36),
        ("cam3d_front.png", rot(math.radians(205), math.radians(12)), 0.38),
        ("cam3d_side.png", rot(math.radians(-62), math.radians(-8)), 0.34),
    ]
    for name, R, dist in views:
        render(W, H, R, np.array([0, 0, -dist]), 40, bg, art, "/home/claude/preview/" + name)
