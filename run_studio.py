from mujoco.studio import app as studio_app
from mujoco.studio import launch_passive, viewer_protocol
from arm_wave_plugin import ArmWavePlugin
from tabletop_scene import TabletopScenePlugin


def main() -> None:
    # gfx="web" runs the full MuJoCo Studio UI in your browser with no Windows
    # DPI click-offset bug and avoids the MuJoCo 4.2.0 native_viewer.py
    # "ValueError: Target not found: " crash.
    config = viewer_protocol.ViewerConfig(
        title="SO-101 Tabletop Test",
        width=1280,
        height=720,
        gfx="web",
        private=True,
        open_browser=True,
    )
    launch_passive.run(
        config,
        plugins=[
            studio_app.App(),
            *studio_app.SIM_PLUGINS,
            TabletopScenePlugin(),
            ArmWavePlugin(),
        ],
    )


if __name__ == "__main__":
    main()