"""Historical plan fit for a candidate context layer. No scene output.

Uses a cropped public-domain plan, not a survey. Marker picks are
manually read from the atlas; projected positions are approximations.
Dependencies: Pillow, NumPy, SciPy.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import least_squares

SHA256 = "0e8fe0afb00d02fba050773dc88303d51494ec92a13f5f6762ea3d26cb091cb9"
SOURCE = "https://commons.wikimedia.org/wiki/File:Lanciani_1893%E2%80%931901_%E2%80%93_Foro_Romano,_Colosseo.jpg"
LANDMARKS = {
    "Meta Sudans": ([831, 761], "candidate late Flavian only; completion date uncertain, not selected",
                    "https://colosseo.it/en/area/arch-of-constantine-and-meta-sudans/"),
    "Arch of Titus": ([60, 480], "candidate Domitianic monument; plan is later position, possible ancient relocation remains disputed",
                     "https://colosseo.it/en/marvels/arch-of-titus/"),
    "Colossus base": ([938, 390], "exclude; later Hadrianic relocation, not early Flavian position",
                    "https://colosseo.it/en/marvels/temple-of-venus-and-roma/"),
    "Temple of Venus and Roma": ([460, 368], "exclude; construction began 121 CE",
                                 "https://colosseo.it/en/marvels/temple-of-venus-and-roma/"),
    "Arch of Constantine": ([832, 923], "exclude; dedicated 315 CE",
                           "https://colosseo.it/en/area/arch-of-constantine-and-meta-sudans/"),
}


def residual(p, pts):
    cx, cy, k, phi = p
    q = pts - [cx, cy]
    u = q[:, 0] * np.cos(phi) + q[:, 1] * np.sin(phi)
    v = -q[:, 0] * np.sin(phi) + q[:, 1] * np.cos(phi)
    return (np.sqrt((u / (94.5 * k)) ** 2 + (v / (78 * k)) ** 2) - 1) * k * 85


def evaluate(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Plan differs from the pinned public-domain source")
    raw = np.array(Image.open(path).convert("RGB"), dtype="int16")
    if raw.shape != (972, 1643, 3):
        raise ValueError("Unexpected raster dimensions")
    r, g, b = np.moveaxis(raw, -1, 0)
    blue = (b-r > 18) & (g-r > 8) & (r < 170) & (b > 70)
    picks = []
    # Partial outer blue rim: it is the atlas's modern overlay, not an
    # ancient wall drawing. The narrow sample search windows avoid labels.
    for x in range(1110, 1640, 20):
        y = np.where(blue[320:540, x])[0] + 320
        picks.append([x, y[0] + 1.5])
    for y in range(500, 956, 20):
        x = np.where(blue[y, 990:1240])[0] + 990
        if 800 < y < 875:
            x = x[x >= 1025]
        picks.append([x[0] + 1.5, y])
    points = np.array(picks, float)
    train, reserve = points[::2], points[1::2]
    fit = least_squares(residual, [1430, 715, 4.7, .3], args=(train,),
                        loss="soft_l1", f_scale=3,
                        bounds=([1370, 650, 3.8, -.2], [1500, 770, 5.5, .6]))
    if not fit.success:
        raise RuntimeError(fit.message)
    cx, cy, k, phi = fit.x

    def xy(p):
        q = np.array(p) - [cx, cy]
        return [(q[0]*np.cos(phi)+q[1]*np.sin(phi))/k,
                (q[0]*np.sin(phi)-q[1]*np.cos(phi))/k]

    def stats(points):
        err = np.abs(residual(fit.x, points))
        return {"n":len(points), "median_px":float(np.median(err)),
                "max_px":float(np.max(err)),
                "median_nominal_m":float(np.median(err)/k)}
    arch_pier_picks=[[68.5,461.0],[53.0,500.5]]
    axis=np.array(xy(arch_pier_picks[1]))-np.array(xy(arch_pier_picks[0]))
    axis=axis/np.linalg.norm(axis)
    return {"arch_of_titus_manual_pier_picks_px":arch_pier_picks,
            "arch_of_titus_axis_candidate":axis.tolist(), "source": SOURCE, "source_sha256": SHA256, "source_license": "Public Domain Mark",
            "map_mixed_dates": True, "selected_scene": False,
            "caveat": "Partial historical plan aligned to ideal CP1 ellipse; held-out points test only the edge fit, not absolute position or dating.",
            "ideal_ellipse_axes_m": [189,156], "center_px":[cx,cy], "pixels_per_m":k,
            "angle_clockwise_from_raster_x_rad":phi,
            "train":stats(train), "reserve":stats(reserve),
            "train_trace_px":train.tolist(), "reserved_trace_px":reserve.tolist(),
            "landmarks": {name: {"manual_pick_px":p,"estimated_local_m":xy(p),
                                  "date_gate":gate, "historical_source":source}
                          for name,(p,gate,source) in LANDMARKS.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("map", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.map)
    args.out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("train","reserve","landmarks")},indent=2))
