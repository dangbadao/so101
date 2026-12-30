"""Step 1: Capture a single RGB image from the tabletop 'top' camera."""

from pathlib import Path
import mujoco
from PIL import Image
from tabletop_scene import build_tabletop_model

OUT_PATH = Path(__file__).resolve().parent / "top_view.png"


def main() -> None:
    # 1. Build the merged tabletop + SO-101 model and simulation data.
    model = build_tabletop_model()
    data = mujoco.MjData(model)

    # 2. Compute forward kinematics so bodies/cameras are at their initial poses.
    mujoco.mj_forward(model, data)

    # 3. Create an offscreen renderer (480 tall x 640 wide pixels).
    renderer = mujoco.Renderer(model, height=480, width=640)

    # 4. Point the renderer at the named camera defined in so101_tabletop.xml.
    renderer.update_scene(data, camera="top")

    # 5. Render to a NumPy array of shape (480, 640, 3), dtype=uint8 (RGB 0..255).
    rgb = renderer.render()
    print(f"Captured image: shape={rgb.shape}, dtype={rgb.dtype}, min={rgb.min()}, max={rgb.max()}")

    # 6. Save to disk so we can inspect it.
    Image.fromarray(rgb).save(OUT_PATH)
    print(f"Saved to: {OUT_PATH}")

    renderer.close()


if __name__ == "__main__":
    main()
