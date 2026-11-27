# WHAT IF? — daily episode runbook

This repo drives the automated daily "What If?" YouTube Short.
`kit/` is the production kit from EP01 (procedural low-poly Blender pipeline). Read `kit/README.md`
for the layout. Every episode is built by copying `kit/` to a work folder and writing new
`scenes/sN.py`, `timeline.py` and `narration.py` (LINES + SPOKEN) for the new story.

## House style (non-negotiable)
- Low-poly 3D, Blender Eevee, muted pastel palette, the Boy character rig from `lib/larp_assets.py`.
- Vertical 1080×1920, 30 fps, roughly 45–85 s.
- Overlays from `lib/overlay.py`: Playfair Display titles (use `features=["lnum"]`), Inter labels/subtitles,
  gold (255,214,140) for money/keywords, green gains, red losses, series mark `WHAT IF?  ·  EP. NN`.
- Narration: Kokoro TTS, voice **am_fenrir**, speed **1.15**, punchy read — put "!" and "..." in SPOKEN
  (subtitles keep LINES). Always synthesize through `to_phonemes()` so "meme"/"memecoin" are said "meem".
  Add new problem words to `FIX_WORDS`.
- Music and SFX come from `build_audio.py` (synthesized, no licensed audio).
- Fictional UIs and brands only. No real logos, real people, or real company names in visuals.
- Finance topics: label unrealized values, keep figures approximate, add a small "not financial advice" footnote.
- No preview/sample renders. Go straight to the full render.

## Setup in a fresh workspace
```
pip install --break-system-packages bpy kokoro-onnx soundfile scipy pillow librosa
mkdir -p kit/tts
curl -L -o kit/tts/model.onnx  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o kit/tts/voices.npz  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
Never commit `tts/` (the model is >100 MB).

## Render budget
The workspace has no GPU. EP01 (83 s) took ~3¾ h at `--pct 50 --samples 3`. Keep episodes ≤ 60 s,
reuse existing sets (bedroom, city, penthouse, classroom, dining room, rooftop), and render at
`--pct 50 --samples 3`; compose.py upscales to 1080×1920.

## Topics
Pick a fresh, punchy "What If…?" premise that fits the channel: relatable teen/young-adult life,
money and internet culture, everyday absurd hypotheticals, with a comic twist ending.
Check `episodes/LOG.md` and never repeat a premise.

## Publishing
1. Final file: `episodes/EPNN_<slug>.mp4` (must be < 100 MB). Commit and push to `main`.
2. Public URL: `https://raw.githubusercontent.com/olvinT2/what-if-uploads/main/episodes/<file>`.
3. Upload with Windsor.ai (connector `youtube`, action `upload_video`): title ≤ 100 chars ending in
   `#shorts`, description with hashtags, `made_for_kids: false`, `privacy_status: public`, category `24` (Entertainment).
4. Append a line to `episodes/LOG.md`: date, EP number, title, premise, YouTube URL. Commit and push.
