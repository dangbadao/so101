"""Simple SO-101 tabletop arm up/down test using MuJoCo's classic passive viewer."""

import time
import numpy as np
import mujoco
import mujoco.viewer
from tabletop_scene import build_tabletop_model

FREQ_HZ = 0.5
RAMP_S = 0.5


def main() -> None:
    model = build_tabletop_model()
    data = mujoco.MjData(model)

    lift_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, "shoulder_lift")
    elbow_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, "elbow_flex")

    lift_lo, lift_hi = model.actuator_ctrlrange[lift_id]
    elbow_lo, elbow_hi = model.actuator_ctrlrange[elbow_id]

    with mujoco.viewer.launch_passive(model, data) as viewer:
        while viewer.is_running():
            step_start = time.perf_counter()

            t = data.time
            ramp = min(1.0, t / RAMP_S)
            wave = ramp * np.sin(2.0 * np.pi * FREQ_HZ * t)

            data.ctrl[:] = 0.0
            data.ctrl[lift_id] = np.clip(-0.35 + 0.50 * wave, lift_lo, lift_hi)
            data.ctrl[elbow_id] = np.clip(-0.15 + 0.35 * wave, elbow_lo, elbow_hi)

            mujoco.mj_step(model, data)
            viewer.sync()

            time_until_next = model.opt.timestep - (time.perf_counter() - step_start)
            if time_until_next > 0:
                time.sleep(time_until_next)


if __name__ == "__main__":
    main()
