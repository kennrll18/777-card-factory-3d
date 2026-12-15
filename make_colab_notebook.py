"""
Generates the self-contained Google Colab notebook (`card_factory_777_blender_colab.ipynb`)
by base64-embedding all Python scene modules (`config.py`, `geometry_utils.py`,
`materials.py`, `rooms.py`, `build_scene.py`) so the user can upload a single `.ipynb`
file to Colab and click Runtime -> Run All.
"""

import base64
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
MODULES = ["config.py", "geometry_utils.py", "materials.py", "rooms.py", "build_scene.py"]


def md_cell(text: str):
    lines = [line + "\n" for line in text.strip("\r\n").splitlines()]
    return {"cell_type": "markdown", "metadata": {}, "source": lines}


def code_cell(text: str):
    lines = [line + "\n" for line in text.strip("\r\n").splitlines()]
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": lines}


def build_notebook() -> pathlib.Path:
    b64_entries = []
    for mod in MODULES:
        data = (ROOT / mod).read_bytes()
        b64 = base64.b64encode(data).decode("ascii")
        b64_entries.append(f"    '{mod}': '{b64}',")
    bundle_dict = "{\n" + "\n".join(b64_entries) + "\n}"

    cells = [
        md_cell(
            """
# 777 Card Factory — Headless Blender Cycles GPU Renderer

This self-contained notebook builds the full **30×60 ft 777 Card Factory** 3D model (updated Lobby with twin light-oak Reception desk + 5-tier stepped gold-lit slab island in front of the Slab Wall, Lounge with relocated dark marble desk + Pokémon mural, Tournament Hall, and full Back Room with BR, Vending, Microwave, Rip n Ship, Partition, Podcast Studio, Office, Stockroom & Garage Door) and renders **9 Cycles GPU views** plus `.blend` and `.glb` exports.

### Before clicking **Run All**:
1. Select **Runtime → Change runtime type → T4 GPU** (or L4 / A100).
2. Adjust resolution, samples, or lighting mood in **Step 3**.
3. Click **Runtime → Run all**.
"""
        ),
        code_cell(
            """
#@title 1. Check GPU & Install Blender 4.2 LTS (Headless)
import os, subprocess, pathlib

gpu_out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True)
print("GPU:", gpu_out.stdout.strip() if gpu_out.returncode == 0 and gpu_out.stdout.strip() else "None (CPU fallback)")

BLENDER_VERSION = "4.2.3"
BLENDER_DIR = pathlib.Path(f"/content/blender-{BLENDER_VERSION}-linux-x64")
BLENDER_BIN = BLENDER_DIR / "blender"
if not BLENDER_BIN.exists():
    tar_path = f"/content/blender-{BLENDER_VERSION}-linux-x64.tar.xz"
    url = f"https://download.blender.org/release/Blender4.2/blender-{BLENDER_VERSION}-linux-x64.tar.xz"
    subprocess.run(["wget", "-q", "--show-progress", "-O", tar_path, url], check=True)
    subprocess.run(["tar", "-xf", tar_path, "-C", "/content"], check=True)
    os.remove(tar_path)
print("Blender ready:", BLENDER_BIN)
"""
        ),
        code_cell(
            f"""
#@title 2. Unpack 777 Card Factory Scene Modules & Optional Google Drive Output
import base64, pathlib

USE_GOOGLE_DRIVE_OUTPUT = False #@param {{type:"boolean"}}
DRIVE_SUBFOLDER = "777_card_factory_renders" #@param {{type:"string"}}

WORK_DIR = pathlib.Path("/content/card_factory_777")
WORK_DIR.mkdir(parents=True, exist_ok=True)
BUNDLED = {bundle_dict}
for fname, payload in BUNDLED.items():
    (WORK_DIR / fname).write_bytes(base64.b64decode(payload))
print("Unpacked:", sorted(p.name for p in WORK_DIR.glob("*.py")))

if USE_GOOGLE_DRIVE_OUTPUT:
    from google.colab import drive
    drive.mount("/content/drive")
    OUT_DIR = pathlib.Path("/content/drive/MyDrive") / DRIVE_SUBFOLDER
else:
    OUT_DIR = pathlib.Path("/content/renders_777")
OUT_DIR.mkdir(parents=True, exist_ok=True)
print("Output folder:", OUT_DIR)
"""
        ),
        code_cell(
            """
#@title 3. Render Settings
SAMPLES = 64 #@param {type:"slider", min:16, max:256, step:16}
RESOLUTION = "1440x900" #@param ["1280x720", "1440x900", "1920x1080", "2560x1440"]
LIGHTING_MOOD = "evening_storefront" #@param ["evening_storefront", "daylight", "night_neon"]
VIEWS = "all" #@param {type:"string"}
EXPORT_GLB = True #@param {type:"boolean"}
"""
        ),
        code_cell(
            """
#@title 4. Run Headless Blender Cycles GPU Render
import subprocess

cmd = [
    str(BLENDER_BIN), "--background", "--python", str(WORK_DIR / "build_scene.py"), "--",
    "--samples", str(SAMPLES),
    "--res", RESOLUTION,
    "--mood", LIGHTING_MOOD,
    "--out", str(OUT_DIR),
    "--views", VIEWS,
]
if EXPORT_GLB:
    cmd.append("--export-glb")

proc = subprocess.run(cmd, text=True)
assert proc.returncode == 0, f"Blender exited with code {proc.returncode}"
"""
        ),
        code_cell(
            """
#@title 5. Preview All 9 Renders Inline & Package Download ZIP
import shutil
from IPython.display import display, Image, Markdown

pngs = sorted(OUT_DIR.glob("*.png"))
for p in pngs:
    display(Markdown(f"### `{p.name}`"))
    display(Image(filename=str(p), width=900))

zip_path = shutil.make_archive("/content/777_card_factory_renders", "zip", str(OUT_DIR))
print("Packaged ZIP:", zip_path)
# Uncomment to trigger automatic browser download:
# from google.colab import files; files.download(zip_path)
"""
        ),
    ]

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10"},
            "accelerator": "GPU",
        },
        "cells": cells,
    }
    out_path = ROOT / "card_factory_777_blender_colab.ipynb"
    out_path.write_text(json.dumps(nb, indent=2), encoding="utf-8")
    print(f"Generated {out_path} ({out_path.stat().st_size:,} bytes)")
    return out_path


if __name__ == "__main__":
    build_notebook()
