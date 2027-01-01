"""Builds the SO-101 arm mounted on the tabletop scene using MuJoCo MjSpec.

Mirrors the attachment logic in env.py (without requiring gymnasium) and
spreads out the four cubes so they do not overlap at (0.23, 0, 0.015).
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import mujoco
from mujoco.studio import messages, plugin

ROOT = Path(__file__).resolve().parent
SCENE_PATH = ROOT / "so101_tabletop.xml"
ARM_PATH = ROOT / "robotstudio_so101" / "so101.xml"
MOUNT_SITE = "so101_mount"
ARM_COLOR = (0.30, 0.62, 0.68)

# Non-overlapping starting positions on the z=0 table (cubes are 3 cm wide).
CUBE_POSITIONS = {
    "red_cube": (0.20, -0.08, 0.015),
    "green_cube": (0.26, -0.08, 0.015),
    "blue_cube": (0.20, -0.02, 0.015),
    "yellow_cube": (0.26, -0.02, 0.015),
}


def build_tabletop_model(recolor_arm: bool = True) -> mujoco.MjModel:
    """Compile so101_tabletop.xml with robotstudio_so101/so101.xml attached."""
    spec = mujoco.MjSpec.from_file(str(SCENE_PATH))
    arm = mujoco.MjSpec.from_file(str(ARM_PATH))

    if recolor_arm:
        for material in arm.materials:
            if not material.name.startswith("sts3215"):
                material.rgba = [*ARM_COLOR, 1.0]

    # Attaching drops the arm's tuned physics options; keep them if scene has none.
    if ET.parse(SCENE_PATH).getroot().find("option") is None:
        for name in dir(arm.option):
            if not name.startswith("_"):
                setattr(spec.option, name, getattr(arm.option, name))

    for name, pos in CUBE_POSITIONS.items():
        body = spec.body(name)
        if body is not None:
            body.pos = pos

    # 45-degree camera on the opposite side of the arm looking at (0.22, 0, 0).
    # Added here (instead of editing so101_tabletop.xml) to keep upstream XML clean.
    spec.worldbody.add_camera(
        name="front_45",
        pos=[0.50, 0.0, 0.28],
        xyaxes=[0.0, 1.0, 0.0, -0.7071, 0.0, 0.7071],
        fovy=60,
    )

    if spec.site(MOUNT_SITE) is not None:
        spec.attach(arm, site=MOUNT_SITE, prefix="")
    else:
        spec.attach(arm, frame=spec.worldbody.add_frame(), prefix="")

    return spec.compile()


class TabletopScenePlugin(plugin.SimPlugin):
    """Provides the combined tabletop + SO-101 scene to MuJoCo Studio."""

    @messages.handler
    def on_load_model(self, event: messages.LoadModelEvent) -> bool:
        model = build_tabletop_model()
        self.handle.set_model(model, watch=(SCENE_PATH, ARM_PATH))
        return True
