# SO-101 Project — Terminal Command Cheat Sheet

Replace `C:\so101` if you move the folder. All commands are for Windows PowerShell.

Set a short variable once per terminal session so commands stay brief (optional):

```powershell
$PY = "C:\Users\DELL\AppData\Local\Python\pythoncore-3.15-64\python.exe"
cd C:\so101
```

---

## 1. Run Simulation

**MuJoCo Studio in browser (recommended — no DPI click-offset bug):**
```powershell
& $PY run_studio.py
```

**Same Studio plugins via CLI loader:**
```powershell
& $PY -m mujoco.studio.viewer --gfx=web --private --plugins tabletop_scene.py,arm_wave_plugin.py
```

**Classic passive desktop viewer (`mujoco.viewer`):**
```powershell
& $PY test_arm_up_down.py
```

*(Press `Ctrl+C` in the terminal to stop the web viewer.)*

---

## 2. Learning Steps (Vision Pipeline)

**Step 1 — Move arm to `HOME` pose & capture `front_view.png` and `front_45_view.png`:**
```powershell
& $PY step1_camera_snapshot.py
```

**Step 2 — Detect colored cubes + green box in `front_view.png` → saves `front_detected.png`:**
```powershell
& $PY step2_color_detection.py
```

---

## 3. Git Sync (Local ↔ GitHub)

**Check what changed:**
```powershell
cd C:\so101
git status
```

**Save and push your changes to GitHub:**
```powershell
cd C:\so101
git add .
git commit -m "Describe your change"
git push
```

**Pull changes edited on github.com down to your PC:**
```powershell
cd C:\so101
git pull
```

---

## 4. Cleanup Unnecessary Files

```powershell
cd C:\so101
Remove-Item "MJMODEL.TXT" -Force -ErrorAction SilentlyContinue
Remove-Item "MUJOCO_LOG.TXT" -Force -ErrorAction SilentlyContinue
Remove-Item "__pycache__" -Recurse -Force -ErrorAction SilentlyContinue
```

---

## 5. For a Friend (No VS Code / No Git)

1. Go to `https://github.com/dangbadao/so101` → **Code → Download ZIP** → unzip.
2. Open PowerShell inside the unzipped folder and run:
```powershell
pip install mujoco mujoco-studio numpy pillow
python run_studio.py
```
