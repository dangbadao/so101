import numpy as np
import mujoco
from mujoco.studio import messages, plugin


class ArmWavePlugin(plugin.SimPlugin):
    """Smoothly waves the SO-101 arm up and down in MuJoCo Studio."""

    def __init__(self) -> None:
        self.shoulder_lift_id: int = -1
        self.elbow_flex_id: int = -1
        self.freq_hz: float = 0.5
        self.ramp_s: float = 0.5

    @messages.handler
    def on_post_model(self, event: messages.PostModelEvent) -> None:
        model = event.model
        self.shoulder_lift_id = mujoco.mj_name2id(
            model, mujoco.mjtObj.mjOBJ_ACTUATOR, "shoulder_lift"
        )
        self.elbow_flex_id = mujoco.mj_name2id(
            model, mujoco.mjtObj.mjOBJ_ACTUATOR, "elbow_flex"
        )

    @messages.handler
    def on_pre_step(self, event: messages.PreStepEvent) -> None:
        model, data = event.model, event.data
        t = data.time
        ramp = min(1.0, t / self.ramp_s)
        wave = ramp * np.sin(2.0 * np.pi * self.freq_hz * t)

        data.ctrl[:] = 0.0
        if self.shoulder_lift_id >= 0:
            lo, hi = model.actuator_ctrlrange[self.shoulder_lift_id]
            data.ctrl[self.shoulder_lift_id] = np.clip(
                -0.35 + 0.50 * wave, lo, hi
            )
        if self.elbow_flex_id >= 0:
            lo, hi = model.actuator_ctrlrange[self.elbow_flex_id]
            data.ctrl[self.elbow_flex_id] = np.clip(
                -0.15 + 0.35 * wave, lo, hi
            )