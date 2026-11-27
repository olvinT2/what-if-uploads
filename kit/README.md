# WHAT IF? — LARP SIM · Episode 01 production package

Procedural low-poly Blender pipeline for vertical 3D shorts (Blender 4.2+ / 5.x, Eevee).
Everything (sets, characters, screens, music, SFX, typography) is generated from code, so a new
episode is a new set of `scenes/sN.py` files plus a new `timeline.py` / `narration.py`.

## Layout
```
lib/larp_assets.py     palette, materials, primitives, Boy character (pivot rig + POSES), bedroom,
                       lights, cameras, keyframe helpers (interp, key_hide, cut_to, seq_mat...)
lib/larp_world.py      city generator, luxury tower, penthouse, classroom, dining room, rooftop,
                       cars, trees, phone, monitors, cash, candlesticks, noodles, walk cycle
lib/screens.py         fictional in-world UIs (FROGDEX app, social posts, calendars, phone screens)
lib/textures.py        posters + font helper
lib/overlay.py         house typography: serif title cards, subtitles, callouts, chips, bars, bubbles
scenes/s1.py … s7.py   one script per scene: builds, animates, saves blend/sN.blend, renders
scenes/common.py       scene runner (--stills / --anim / --pct / --samples)
scenes/timeline.py     master edit timeline (frames per scene, VO placement)
scenes/narration.py    narration lines -> Kokoro TTS -> audio/vo/*.wav
scenes/build_audio.py  synthesized music + SFX + VO mix -> audio/mix.wav
scenes/compose.py      upscale, overlays, transitions, subtitles, mux -> output/*.mp4
scenes/asset_library.py  writes assets/larp_asset_library.blend (all reusable assets as collections)
blend/sN.blend         editable scene files (open in Blender; textures are relative paths)
assets/textures/       generated textures and screen image sequences
fonts/                 Playfair Display, Inter, Cormorant Garamond (SIL Open Font License)
PRODUCTION_NOTES.md    narration script with timings + scene-by-scene timing
```

## Rebuild the episode
```
pip install bpy kokoro-onnx soundfile scipy pillow     # or run scene scripts inside Blender
cd scenes
python3 s1.py --anim --pct 100 --samples 16             # repeat for s2..s7 (full-res, cleaner)
python3 narration.py && python3 build_audio.py
python3 compose.py                                      # -> output/WHAT_IF_LARP_EP01_1080x1920.mp4
```
compose.py upscales whatever resolution was rendered to 1080x1920; at `--pct 100` it is a no-op.
The shipped cut was rendered at 540x960 / 3 samples on a 2-core CPU and upscaled; re-rendering
at `--pct 100 --samples 16` on a GPU gives a sharper image with the same edit.

## Character rig
`Boy(name, loc, rot_z, sunglasses, chain, colors={...}, hair="short|curly|long|bun|buzz", hood)`.
Pivots in `boy.p`: root, hips, spine, neck, head, shoulderL/R, elbowL/R, wristL/R, hipL/R, kneeL/R,
ankleL/R. Characters face -Y locally (left = +X). Pose with `boy.pose(POSES["sit_type"], frame)`.
Raised arms: shoulder X ≈ -160 with Y +25 (left) / -25 (right).
