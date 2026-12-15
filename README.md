# 777 Card Factory — 3D Architectural Viewer & Blender Cycles GPU Pipeline

Foot-accurate 3D buildout of the **30 × 60 ft 777 Card Factory** storefront, updated Lobby, Lounge, Tournament Hall, and Back Room (`BR`, `Vending`, `Microwave`, `Rip n Ship`, `Partition`, `Podcast Studio`, `Office`, `Stockroom`, and `14 ft Garage Door`).

## 1. Instant Interactive 3D Preview (Three.js)
Open `viewer.html` (or `index.html`) directly in Chrome/Edge or deploy to GitHub Pages:
- **9 Camera Presets:** Dollhouse 3D, Top-Down Blueprint, Exterior Storefront, Lobby Hero, 777 Stepped Slab Island, Lounge & Relocated Marble Desk, Tournament Hall, Vending & Rip n Ship, and Podcast / Office / Stockroom.
- **Mobile-Ready Multi-Touch:** 1-finger orbit, 2-finger pinch-to-zoom & pan, smooth inertia, right-side `+`/`-`/`↺` buttons, collapsible Options drawer, and baked shadow maps for smooth mobile FPS.
- **Toggles:** Ceiling Cutaway (dollhouse vs interior ceiling), 3 Lighting Moods (`Evening Showroom`, `Bright Retail`, `Late-Night Neon`), Room Labels, and Save PNG.

## 2. Photorealistic Path-Traced Renders (Blender Cycles on Google Colab GPU)
1. Open `card_factory_777_blender_colab.ipynb` in Google Colab (or the VS Code/Antigravity Colab extension).
2. Select **Runtime → Change runtime type → T4 GPU** (or L4 / A100).
3. Click **Runtime → Run all** to generate all 9 Cycles PNG renders, `777_card_factory.blend`, `777_card_factory.glb`, and a `.zip` download.
