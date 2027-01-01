"""Step 2: Detect the 4 colored cubes (and green box) in front_view.png.

Uses only NumPy + Pillow (no OpenCV required).
Outputs:
  - Printed pixel centers (u, v) and blob areas in pixels.
  - front_detected.png with crosshairs and labels drawn on each detected object.
"""

from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
IN_PATH = ROOT / "front_view.png"
OUT_PATH = ROOT / "front_detected.png"

# Pillow HSV uses 0..255 for ALL three channels (H, S, V):
#   H (Hue)        = pure color (wraps around: 0 and 255 are both red)
#   S (Saturation) = color richness (low S = white/gray/beige table)
#   V (Value)      = brightness (low V = dark/shadow)
#
# Each entry is a list of (h_min, h_max) ranges so red can wrap around 0/255.
COLOR_RANGES = {
    "red":    [(0, 12), (242, 255)],
    "yellow": [(22, 48)],
    "green":  [(65, 110)],
    "blue":   [(145, 185)],
}
MIN_SAT = 120   # Filters out the beige table (S ~ 63) and gray walls.
MIN_VAL = 40    # Keeps shadowed cube faces while ignoring near-black pixels.

# Area bounds (in pixels) to tell a cube apart from noise and the large box.
MIN_BLOB_AREA = 300
MAX_CUBE_AREA = 6000


def make_color_mask(hsv: np.ndarray, hue_ranges: list[tuple[int, int]]) -> np.ndarray:
    """Return a 2D boolean array (H, W): True where pixel matches the color."""
    # Split the (height, width, 3) array into three 2D arrays.
    h = hsv[:, :, 0]
    s = hsv[:, :, 1]
    v = hsv[:, :, 2]

    # Combine all hue ranges with OR (important for red, which wraps 255 -> 0).
    hue_ok = np.zeros(h.shape, dtype=bool)
    for h_lo, h_hi in hue_ranges:
        hue_ok |= (h >= h_lo) & (h <= h_hi)

    return hue_ok & (s >= MIN_SAT) & (v >= MIN_VAL)


def find_blobs(mask: np.ndarray, min_area: int = MIN_BLOB_AREA) -> list[dict]:
    """Group connected True pixels into separate blobs using BFS flood-fill.

    Each returned dict has:
      - area: number of pixels in the blob
      - uv:   (u, v) center pixel = (column_x, row_y)
    """
    height, width = mask.shape
    visited = np.zeros_like(mask, dtype=bool)
    blobs = []

    # Loop over every True pixel as a potential starting point.
    for r0, c0 in np.argwhere(mask):
        if visited[r0, c0]:
            continue

        # Breadth-first search (BFS): visit all 4-connected neighbors.
        queue = deque([(int(r0), int(c0))])
        visited[r0, c0] = True
        rows, cols = [], []

        while queue:
            r, c = queue.popleft()
            rows.append(r)
            cols.append(c)
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < height and 0 <= nc < width:
                    if mask[nr, nc] and not visited[nr, nc]:
                        visited[nr, nc] = True
                        queue.append((nr, nc))

        area = len(rows)
        if area >= min_area:
            # Image coordinate convention: u = column (x, left->right), v = row (y, top->bottom).
            u = float(np.mean(cols))
            v = float(np.mean(rows))
            blobs.append({"area": area, "uv": (u, v)})

    # Largest blob first.
    blobs.sort(key=lambda b: b["area"], reverse=True)
    return blobs


def draw_marker(draw: ImageDraw.ImageDraw, uv: tuple[float, float], label: str) -> None:
    """Draw a crosshair and label at pixel (u, v)."""
    u, v = int(round(uv[0])), int(round(uv[1]))
    r = 8
    draw.line((u - r, v, u + r, v), fill=(255, 255, 255), width=2)
    draw.line((u, v - r, u, v + r), fill=(255, 255, 255), width=2)
    draw.ellipse((u - 3, v - 3, u + 3, v + 3), fill=(0, 0, 0), outline=(255, 255, 255))
    draw.text((u + 10, v - 6), label, fill=(0, 0, 0))


def main() -> None:
    # 1. Load RGB image and convert to HSV (both shape (480, 640, 3), uint8).
    img = Image.open(IN_PATH).convert("RGB")
    hsv = np.array(img.convert("HSV"))
    draw = ImageDraw.Draw(img)

    print(f"Loaded {IN_PATH.name}: size={img.size} (width x height)\n")

    detections = {}

    # 2. Detect blobs for each color.
    for color, hue_ranges in COLOR_RANGES.items():
        mask = make_color_mask(hsv, hue_ranges)
        blobs = find_blobs(mask)
        print(f"[{color}] found {len(blobs)} blob(s): " +
              ", ".join(f"area={b['area']}px uv=({b['uv'][0]:.1f}, {b['uv'][1]:.1f})" for b in blobs))

        if color == "green":
            # Green appears in BOTH the large box and the small green cube.
            for b in blobs:
                name = "green_box" if b["area"] > MAX_CUBE_AREA else "green_cube"
                detections[name] = b
        elif blobs:
            # For red, yellow, and blue, pick the largest cube-sized blob.
            cube_blobs = [b for b in blobs if b["area"] <= MAX_CUBE_AREA]
            if cube_blobs:
                detections[f"{color}_cube"] = cube_blobs[0]

    # 3. Draw all detected centers and save the annotated image.
    print("\nDetected objects:")
    for name, b in detections.items():
        u, v = b["uv"]
        print(f"  {name:12s} -> u={u:6.1f}, v={v:6.1f}  (area={b['area']} px)")
        draw_marker(draw, b["uv"], f"{name} ({int(round(u))},{int(round(v))})")

    img.save(OUT_PATH)
    print(f"\nSaved annotated image to: {OUT_PATH}")


if __name__ == "__main__":
    main()
