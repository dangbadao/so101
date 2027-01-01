"""Step 1: Move the arm to HOME pose and capture RGB images from scene cameras."""

from pathlib import Path
import numpy as np
import mujoco
from PIL import Image
from tabletop_scene import build_tabletop_model

OUT_DIR = Path(__file__).resolve().parent

JOINTS = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper")
# Same folded HOME pose as env.py: degrees for arm joints, 0-100 for gripper.
HOME = (0.0, -60.0, 60.0, 35.0, 0.0, 30.0)
CAMERAS = ("front", "front_45")


def main() -> None:
    # 1. Build the merged tabletop + SO-101 model and simulation data.
    model = build_tabletop_model()
    data = mujoco.MjData(model)

    # 2. Set the arm joints to the folded HOME pose.
    for i, name in enumerate(JOINTS):
        qadr = model.joint(name).qposadr[0]
        act_id = model.actuator(name).id
        lo, hi = model.actuator_ctrlrange[act_id]
        if name == "gripper":
            val = lo + (HOME[i] / 100.0) * (hi - lo)
        else:
            val = np.deg2rad(HOME[i])
        val = np.clip(val, lo, hi)
        data.qpos[qadr] = val
        data.ctrl[act_id] = val

    # 3. Compute forward kinematics so bodies/cameras are at their updated poses.
    mujoco.mj_forward(model, data)

    # 4. Create an offscreen renderer (480 tall x 640 wide pixels).
    renderer = mujoco.Renderer(model, height=480, width=640)

    # 5. Capture from each camera so we can compare which sees all 4 cubes best.
    for cam in CAMERAS:
        renderer.update_scene(data, camera=cam)
        rgb = renderer.render()
        out_path = OUT_DIR / f"{cam}_view.png"
        Image.fromarray(rgb).save(out_path)
        print(f"[{cam}] shape={rgb.shape}, saved to: {out_path}")

    renderer.close()


if __name__ == "__main__":
    main()
