---
license: apache-2.0
---

# SO-101 Tabletop (MuJoCo)

A step-by-step robotics project controlling the **SO-101 arm** on a tabletop scene in **MuJoCo 4.2.0**.

**Final goal:** use the scene cameras to detect the 4 colored cubes (`red_cube`, `green_cube`, `blue_cube`, `yellow_cube`) and automatically pick and place them into the green box.

Based on [`lerobot/so101-tabletop-mujoco`](https://huggingface.co/datasets/lerobot/so101-tabletop-mujoco) — the original **LeRobot EnvHub** files (`env.py`, `requirements.txt`, `so101_tabletop.xml`, `robotstudio_so101/`, `textures/`, `media/`) are kept intact so this repo remains compatible with LeRobot.

![Front and wrist cameras](media/cameras.png)

## Quick Start

Run with the Python environment that has `mujoco 4.2.0` and `mujoco-studio 4.2.0` installed:

```powershell
# 1. MuJoCo Studio web viewer (recommended on Windows — avoids simulate.exe DPI click-offset bug)
python run_studio.py

# 2. Same plugins via Studio's built-in CLI loader
python -m mujoco.studio.viewer --gfx=web --private --plugins tabletop_scene.py,arm_wave_plugin.py

# 3. Classic passive desktop viewer
python test_arm_up_down.py

# 4. Step 1: capture a snapshot from the overhead "top" camera
python step1_camera_snapshot.py
```

## Learning Roadmap

- [x] **Step 0 — Scene & control setup:** merge `robotstudio_so101/so101.xml` onto `so101_tabletop.xml` (`so101_mount` site), spread out the 4 cubes so they don't overlap, and wave `shoulder_lift` + `elbow_flex` via a MuJoCo Studio `SimPlugin`.
- [x] **Step 1 — Camera snapshot:** render an RGB frame `(480, 640, 3)` from the `top` camera to `top_view.png`. *(Discovery: at `qpos = 0`, the arm blocks the blue and yellow cubes from the overhead camera — move to a folded `HOME` pose before detecting.)*
- [ ] **Step 2 — Color detection:** detect cube centroids `(u, v)` from the camera image.
- [ ] **Step 3 — Pixel → world mapping:** convert `(u, v)` to table coordinates `(x, y)` in meters.
- [ ] **Step 4 — Inverse Kinematics:** move `gripperframe` to `(x, y, z)` using `mj_jacSite`.
- [ ] **Step 5 — Pick-and-place state machine:** approach → descend → grasp → lift → move to box → release.

## Files

| File | Description |
|---|---|
| `run_studio.py` | Launches MuJoCo Studio (`gfx="web"`, localhost only) with `TabletopScenePlugin` and `ArmWavePlugin` |
| `tabletop_scene.py` | Merges `so101_tabletop.xml` + `robotstudio_so101/so101.xml` via `MjSpec.attach`, spreads cubes out, and provides `TabletopScenePlugin` |
| `arm_wave_plugin.py` | Example `SimPlugin` that waves `shoulder_lift` and `elbow_flex` using `@messages.handler` |
| `test_arm_up_down.py` | Standalone arm wave test using `mujoco.viewer.launch_passive` |
| `step1_camera_snapshot.py` | Captures an RGB image from the `top` camera and saves `top_view.png` |
| `top_view.png` | Output image from Step 1 |
| `env.py` | Original LeRobot EnvHub entry point (`make_env`), Gymnasium env, and `LEROBOT_SIM` |
| `requirements.txt` | Original LeRobot EnvHub dependencies (`mujoco==3.3.7`, `gymnasium`, `numpy`, `huggingface_hub`) |
| `so101_tabletop.xml` | Scene definition: room, table, 4 cubes, green box, lights, cameras, and `so101_mount` site |
| `robotstudio_so101/` | MuJoCo Menagerie SO-101 arm model and STL meshes |
| `textures/wood.png` | Seamless wood grain texture tinted per cube |
| `media/` | Reference preview images from upstream |

## LeRobot Compatibility

`env.py` is preserved from upstream `lerobot/so101-tabletop-mujoco` (`30 fps`, degrees for arm joints, `0–100` for gripper, reward = fraction of cubes in the green box). See the upstream repo for `lerobot-env-server`, `lerobot-rollout`, and `lerobot-eval` commands.

## Licenses

- Scene and `env.py`: Apache-2.0 (from `lerobot/so101-tabletop-mujoco`).
- `robotstudio_so101/`: Apache-2.0 (from MuJoCo Menagerie, derived from TheRobotStudio's SO-ARM100; see `robotstudio_so101/LICENSE`).
