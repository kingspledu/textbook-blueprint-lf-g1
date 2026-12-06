"""Stage 05: Pillow Auto-Trim Right 14% Watermark Margin, 2x2 Split, Grayscale & Pure White Background Cleanup.
Adapted from https://kingspledu.github.io/reading-illustration-pipeline-meta/ for print-ready Grade 1 workbook line-art.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image


def is_white_row(arr: np.ndarray, y: int, x0: int, x1: int, thresh: int = 240) -> bool:
    row = arr[y, x0:x1]
    return float((row >= thresh).mean()) > 0.92


def is_white_col(arr: np.ndarray, x: int, y0: int, y1: int, thresh: int = 240) -> bool:
    col = arr[y0:y1, x]
    return float((col >= thresh).mean()) > 0.92


def trim_white_edges(im_l: Image.Image, inset: int = 2, thresh: int = 242) -> Image.Image:
    arr = np.array(im_l)
    h, w = arr.shape
    x0, y0, x1, y1 = 0, 0, w, h
    while x0 < x1 - 12 and is_white_col(arr, x0, y0, y1, thresh):
        x0 += 1
    while x1 > x0 + 12 and is_white_col(arr, x1 - 1, y0, y1, thresh):
        x1 -= 1
    while y0 < y1 - 12 and is_white_row(arr, y0, x0, x1, thresh):
        y0 += 1
    while y1 > y0 + 12 and is_white_row(arr, y1 - 1, x0, x1, thresh):
        y1 -= 1
    return im_l.crop((
        max(0, x0 - inset),
        max(0, y0 - inset),
        min(w, x1 + inset),
        min(h, y1 + inset),
    ))


def whiten_workbook_background(im: Image.Image, white_thresh: int = 240) -> Image.Image:
    """Convert to crisp grayscale and snap near-white paper/noise pixels to pure #FFFFFF for seamless PDF embedding."""
    gray = im.convert("L")
    arr = np.array(gray)
    arr[arr >= white_thresh] = 255
    return Image.fromarray(arr, mode="L")


def split_2x2_sheet(sheet_path: Path, panel_ids: list[str], out_dir: Path, right_margin_ratio: float = 0.14) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    im = Image.open(sheet_path)
    gray_clean = whiten_workbook_background(im)
    w, h = gray_clean.size

    # 1. Strip right 14% watermark isolation zone
    grid_w = int(round(w * (1.0 - right_margin_ratio)))
    grid_im = gray_clean.crop((0, 0, grid_w, h))
    arr = np.array(grid_im)

    # 2. Find optimal central vertical & horizontal white gutters near midpoints (40%..60%)
    mid_x_range = range(int(grid_w * 0.42), int(grid_w * 0.58))
    mid_y_range = range(int(h * 0.42), int(h * 0.58))
    split_x = max(mid_x_range, key=lambda x: float(arr[:, x].mean()))
    split_y = max(mid_y_range, key=lambda y: float(arr[y, :].mean()))

    quads = [
        (0, 0, split_x, split_y),
        (split_x, 0, grid_w, split_y),
        (0, split_y, split_x, h),
        (split_x, split_y, grid_w, h),
    ]
    saved = []
    for idx, pid in enumerate(panel_ids[:4]):
        sub = trim_white_edges(grid_im.crop(quads[idx]))
        out_path = out_dir / f"{pid}.png"
        sub.save(out_path, format="PNG", optimize=True)
        saved.append({
            "slot_id": pid,
            "file": out_path.name,
            "width_px": sub.width,
            "height_px": sub.height,
            "color_mode": "L_grayscale_pure_white_bg",
        })
    return saved


def main() -> None:
    parser = argparse.ArgumentParser(description="Split 2x2 workbook line-art sheet (14% right watermark margin) into 4 clean grayscale PNGs.")
    parser.add_argument("--sheet", required=True, help="Path to 16:9 2x2 sheet PNG/JPEG")
    parser.add_argument("--panels", required=True, help="Comma-separated 4 slot IDs, e.g. ILLUS_016_01,ILLUS_016_02,ILLUS_016_03,ILLUS_016_04")
    parser.add_argument("--out-dir", required=True, help="Output directory for individual PNGs")
    args = parser.parse_args()
    pids = [x.strip() for x in args.panels.split(",") if x.strip()]
    res = split_2x2_sheet(Path(args.sheet), pids, Path(args.out_dir))
    print(json.dumps({"split_count": len(res), "panels": res}, indent=2))


if __name__ == "__main__":
    main()
