"""Generates src/mesh3d.h - the 3D instant camera body.

Model space (metres): x right, y up, +z towards the user (back of the camera).
The back face sits at z = +D/2 and carries the live camera-back artwork
(body.png + screen, rendered every frame). The lens points to -z.

Vertex: px py pz  nx ny nz  u v  material
Materials:
 0 back artwork      1 body shell (two-tone, procedural)   2 chrome
 3 lens glass        4 flash window                        5 black plastic
 6 ribbed focus ring 7 print (photo card)
"""
import math
import numpy as np

K = 0.18 / 1024.0             # metres per art unit (camera width 0.18 m = 1024 units)
HX, HY, R = 508 * K, 348 * K, 84 * K
D = 0.072                     # body depth
ZB, ZF = D / 2, -D / 2
BAND_Y = (352 - 160) * K      # chrome divider line height (top grey band above)
LENS = (-0.026, -0.006)       # lens centre on the front face (model x, y)

verts, tris = [], []


def V(p, n, uv=(0, 0), m=1):
    verts.append((*p, *n, *uv, float(m)))
    return len(verts) - 1


def outline(hx, hy, r, inset, nc=12):
    r2 = max(r - inset, 1e-4)
    pts, nrm = [], []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(nc + 1):
            a = math.radians(a0 + 90 * k / nc)
            c, s = math.cos(a), math.sin(a)
            pts.append((cx * (hx - r) + c * r2, cy * (hy - r) + s * r2))
            nrm.append((c, s))
    return pts, nrm


def ring_strip(r0, r1):
    n = len(r0)
    for i in range(n):
        j = (i + 1) % n
        tris.append((r0[i], r0[j], r1[j]))
        tris.append((r0[i], r1[j], r1[i]))


def cap(pts, z, nz, m, uvf, ctr=(0.0, 0.0)):
    c = V((ctr[0], ctr[1], z), (0, 0, nz), uvf(*ctr), m)
    ids = [V((x, y, z), (0, 0, nz), uvf(x, y), m) for x, y in pts]
    n = len(ids)
    for i in range(n):
        tris.append((c, ids[i], ids[(i + 1) % n]))


def extrude_box(hx, hy, r, cx, cy, z0, depth, m_side, m_front, uv_front, bevel=0.0008, nc=6):
    """small rounded block on the front face, sticking out by `depth` (towards -z)."""
    rings = []
    zs = [(z0 + 0.002, 0, 0.0), (z0 - depth + bevel, 0, 0.0)]
    for k in range(1, 4):
        t = math.radians(90 * k / 3)
        zs.append((z0 - depth + bevel - bevel * math.sin(t), bevel * (1 - math.cos(t)), t))
    for z, ins, t in zs:
        pts, nrm = outline(hx, hy, r, ins, nc)
        rings.append([V((cx + x, cy + y, z), (nx * math.cos(t), ny * math.cos(t), -math.sin(t)), (0, 0), m_side)
                      for (x, y), (nx, ny) in zip(pts, nrm)])
    for a, b in zip(rings, rings[1:]):
        ring_strip(a, b)
    pts, _ = outline(hx, hy, r, bevel, nc)
    cap([(cx + x, cy + y) for x, y in pts], z0 - depth, -1, m_front,
        lambda x, y: uv_front(x - cx, y - cy), (cx, cy))


def lathe(cx, cy, z0, profile, seg=64):
    """profile: list of (r, dz, material) points; consecutive points form flat-shaded bands."""
    for (ra, za, ma), (rb, zb_, _) in zip(profile, profile[1:]):
        dr, dz = rb - ra, zb_ - za
        L = math.hypot(dr, dz)
        nr, nz = -dz / L, dr / L
        ringA, ringB = [], []
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg
            c, s = math.cos(a), math.sin(a)
            n = (c * nr, s * nr, nz)
            ringA.append(V((cx + c * ra, cy + s * ra, z0 + za), n, (k / seg, 0), ma))
            ringB.append(V((cx + c * rb, cy + s * rb, z0 + zb_), n, (k / seg, 1), ma))
        for k in range(seg):
            tris.append((ringA[k], ringA[k + 1], ringB[k + 1]))
            tris.append((ringA[k], ringB[k + 1], ringB[k]))


def disc(cx, cy, z, r, m, seg=64, nz=-1):
    c = V((cx, cy, z), (0, 0, nz), (0, 0), m)
    ids = [V((cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg), z), (0, 0, nz),
             (math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg)), m) for k in range(seg)]
    for k in range(seg):
        tris.append((c, ids[k], ids[(k + 1) % seg]))


def build():
    verts.clear()
    tris.clear()
    rb2, rbf = 0.0012, 0.0055
    # ---- shell: back bevel -> side -> big rounded front edge
    prof = []
    for deg in (90, 60, 30, 0):
        t = math.radians(deg)
        prof.append((ZB - rb2 + rb2 * math.sin(t), rb2 * (1 - math.cos(t)), math.cos(t), math.sin(t)))
    for deg in range(0, 91, 10):
        t = math.radians(deg)
        prof.append((ZF + rbf - rbf * math.sin(t), rbf * (1 - math.cos(t)), math.cos(t), -math.sin(t)))
    rings = []
    for z, ins, cs, sn in prof:
        pts, nrm = outline(HX, HY, R, ins)
        rings.append([V((x, y, z), (nx * cs, ny * cs, sn), (0, 0), 1) for (x, y), (nx, ny) in zip(pts, nrm)])
    for a, b in zip(rings, rings[1:]):
        ring_strip(a, b)
    # back face with the artwork
    pts, _ = outline(HX, HY, R, rb2)
    cap(pts, ZB, 1, 0, lambda x, y: (x / (2 * 512 * K) + 0.5, 0.5 - y / (2 * 352 * K)))
    # front face
    pts, _ = outline(HX, HY, R, rbf)
    cap(pts, ZF, -1, 1, lambda x, y: (0, 0))

    # ---- lens barrel
    lx, ly = LENS
    lathe(lx, ly, ZF, [
        (0.0385, +0.0020, 2), (0.0385, -0.0040, 2),    # chrome base ring
        (0.0370, -0.0055, 2), (0.0350, -0.0062, 6),    # -> ribbed focus ring
        (0.0350, -0.0215, 2), (0.0325, -0.0240, 2),    # chrome chamfer + front barrel
        (0.0325, -0.0275, 2), (0.0300, -0.0290, 2),    # front chrome lip
        (0.0270, -0.0290, 5), (0.0235, -0.0250, 5)])   # black recess
    disc(lx, ly, ZF - 0.0250, 0.0236, 3)

    # ---- flash window (top band, viewer's right when looking at the front = model -x)
    extrude_box(0.020, 0.0085, 0.003, 0.050, BAND_Y + 0.0140, ZF, 0.0030, 2, 4,
                lambda x, y: (x / 0.020, y / 0.0085))
    # ---- viewfinder window above the lens
    extrude_box(0.0085, 0.0062, 0.0025, -0.032, BAND_Y + 0.0140, ZF, 0.0022, 5, 3,
                lambda x, y: (x / 0.0085, y / 0.0062))
    # ---- small light sensor
    extrude_box(0.0032, 0.0032, 0.0031, 0.012, BAND_Y + 0.0140, ZF, 0.0012, 2, 3,
                lambda x, y: (x / 0.0032, y / 0.0032), nc=8)

    v = np.array(verts, np.float32)
    t = np.array(tris, np.int32)
    return v, t


def write_header(path):
    v, t = build()
    assert len(v) < 65536
    with open(path, "w") as f:
        f.write("// generated by art/genmesh.py - 3D instant camera\n#pragma once\n#include <cstdint>\n")
        f.write(f"static const float kCamDepth = {D:.5f}f;\n")
        f.write(f"static const float kCamBandY = {BAND_Y:.6f}f;\n")
        f.write(f"static const float kCamLensX = {LENS[0]:.5f}f, kCamLensY = {LENS[1]:.5f}f;\n")
        f.write(f"static const unsigned kCamVertCount = {len(v)};\nstatic const unsigned kCamIndexCount = {t.size};\n")
        f.write("static const float kCamVerts[] = {\n")
        for row in v:
            f.write(",".join(f"{x:.6g}" for x in row) + ",\n")
        f.write("};\nstatic const uint16_t kCamIndices[] = {\n")
        flat = t.reshape(-1)
        for i in range(0, len(flat), 24):
            f.write(",".join(str(x) for x in flat[i:i + 24]) + ",\n")
        f.write("};\n")
    print(f"mesh: {len(v)} vertices, {len(t)} triangles -> {path}")


if __name__ == "__main__":
    import os
    write_header(os.path.join(os.path.dirname(__file__), "..", "src", "mesh3d.h"))
