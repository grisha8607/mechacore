"""Parametric roller module. Millimetres, X feed, Y axle, Z vertical."""

import trimesh as tr, numpy as np, csv, json
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

N = 8
pitch = 55
width = 280
assert N >= 2 and pitch > 42 and width > 40
xs = (np.arange(N) - (N - 1) / 2) * pitch
length = N * pitch
out = Path("parts")
out.mkdir(exist_ok=True)
parts = []
scene = tr.Scene()


def cylinder(r, h):
    return tr.creation.cylinder(r, h, sections=64).apply_transform(
        tr.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])
    )


def ring(r, d, h):
    return cylinder(r, h).difference(cylinder(d, h + 2))


def add(name, obj, color, pos):
    assert obj.is_volume
    if not any(n == name for n, *_ in parts):
        obj.export(out / (name + ".stl"))
    obj = obj.copy().apply_translation(pos)
    parts.append((name, obj, color))
    obj.visual.face_colors = list(bytes.fromhex(color[1:]))+[255]
    scene.add_geometry(obj, node_name=f"{name}-{len(parts)}")


rail = tr.creation.box([length, 6, 56])
for x in xs:
    rail = rail.difference(cylinder(6.2, 10).apply_translation([x, 0, 0]))
for sign in [-1, 1]:
    add("rail", rail, "#203d56", [0, sign * (width / 2 + 5), 0])
for x in xs:
    add("axle", cylinder(6, width + 24), "#eeb447", [x, 0, 0])
    add("roller", ring(20, 17, width), "#98bed0", [x, 0, 0])
    for sign in [-1, 1]:
        add("bushing", ring(16.95, 6.1, 14), "#228782", [x, sign * (width / 2 - 7), 0])
with open("bom.csv", "w") as f:
    w = csv.writer(f)
    w.writerow(["Part", "Count", "Single volume mm3"])
    for name, count in Counter(n for n, _, _ in parts).items():
        w.writerow(
            [name, count, round(next(m.volume for n, m, _ in parts if n == name), 2)]
        )
checks = 0
for i, (_, a, _) in enumerate(parts):
    for _, b, _ in parts[:i]:
        if (
            np.minimum(a.bounds[1], b.bounds[1]) > np.maximum(a.bounds[0], b.bounds[0])
        ).all():
            assert a.intersection(b).volume < 0.001
            checks += 1
Path("checks.json").write_text(
    json.dumps(
        dict(
            parts=len(parts), all_closed=True, intersections_tested=checks, overlaps=0
        ),
        indent=2,
    )
)
scene.export("assembly.glb")
fig = plt.figure(figsize=(12, 7), facecolor="#f1f5f7")
ax = fig.add_axes([0.03, 0.06, 0.75, 0.83], projection="3d")
ax.set_axis_off()
ax.set_facecolor('#f1f5f7')
ax.set_proj_type("ortho")
for name, m, c in parts:
    ax.add_collection3d(
        Poly3DCollection(m.triangles, facecolors=c, shade=True, linewidths=0)
    )
ax.auto_scale_xyz(
    [-length / 2, length / 2], [-width / 2 - 12, width / 2 + 12], [-28, 28]
)
ax.set_box_aspect((length, width + 24, 56), zoom=0.93)
ax.view_init(37, -55)
fig.text(
    0.05,
    0.91,
    "MECHACORE    /    ROLLER MODULE",
    weight="bold",
    size=20,
    color="#143149",
)
fig.text(
    0.05,
    0.855,
    "MC–01     •     CONCEPT ASSEMBLY     /     DIMENSIONS IN MM",
    color="#28716d",
)
fig.text(
    0.77,
    0.48,
    f"{N}   Rollers   Ø40 × {width}\n{N}   Axles   Ø12 × {width + 24}\n{2 * N}   Bushings   L14\n2   Rails   {length} × 6 × 56\n\nPitch   {pitch}\nEnvelope   {length} × {width + 24} × 56",
    linespacing=2,
    color="#18374c",
    size=12,
    va="center",
)
fig.text(
    0.05,
    0.055,
    "Review model only    /    Axial retention, frame ties and load rating remain open.",
    color="#495e70",
)
fig.savefig("assembly.png", dpi=120)
fig.savefig("assembly.pdf")
