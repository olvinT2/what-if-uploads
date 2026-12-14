# WHAT IF? — episode runbook

This repo drives the automated "What If?" YouTube Shorts: **two episodes a day** (a morning run and an
afternoon run, America/New_York), **alternating between two styles**:

- **Style A — 3D** (low-poly Blender). `kit/` is the production kit from EP01. Read `kit/README.md` for
  the layout. Build by copying `kit/` to a work folder and writing new `scenes/sN.py`, `timeline.py`
  and `narration.py` (LINES + SPOKEN) for the new story.
- **Style B — 2D** (flat vector cartoon, first used in EP16). See "Style B" below; reusable code lives
  in `kit2d/` once it exists.

**Which style this run makes:** read the `Style` column of the last row in `episodes/LOG.md` and make
the *other* one (3D → 2D, 2D → 3D). Write the style into the new log row.

## Style A — 3D house style (non-negotiable)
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

## Style B — flat 2D cartoon (non-negotiable)
Reference: `episodes/EP16_streamer_reveals_satoshi.mp4` — extract a few frames and match that look.
- Flat vector shapes drawn procedurally in Python (PIL, optionally pycairo/numpy), rendered frame by frame
  at 1080×1920, 30 fps, piped to ffmpeg like `kit/scenes/compose.py`. No 3D, no image generation, no stock art.
- Characters: original only, big round heads (~1/3 of body height), dark outlines (~6 px, #1E1A2E),
  simple dot/arc eyes with highlights, rosy cheeks, flat clothes with one shade colour, chunky shoes.
  Bob, squash-and-stretch and blink so nothing is static. Reuse the series' teen boy (blue hoodie, dark
  hair) as the hero when the story allows, so both styles share a recognisable lead.
- Backgrounds: flat rooms/stages with soft gradients, simple props (shelves, lamps, windows, boxes),
  spotlights and soft drop shadows; saturated but friendly palette (purples, warm yellows, pinks, teal).
- Typography: series mark `WHAT IF?  ·  EP. NN` top centre; rounded **pill labels** near the top for
  counters/state (`VIEWERS · 12,000,000`, `WALLET · …`, coloured outline: green good, red bad, gold money);
  white rounded **speech bubbles** with dark text; big **bold caption subtitles** (Inter 800–900, white,
  thick dark outline, keywords in yellow/red), 1–3 words at a time, popping in word by word.
- Narration, voice, FIX_WORDS/to_phonemes and synthesized music/SFX: same as Style A (reuse
  `kit/scenes/narration.py` and the instruments in `kit/scenes/build_audio.py`).
- Fictional UIs/brands only; same finance rules as Style A.
- **Code reuse:** if `kit2d/` does not exist yet, build the episode as a small reusable kit
  (`kit2d/lib/` for characters, props, backgrounds, typography; `kit2d/scenes/` for the episode's
  timeline/narration/scenes/build_audio/compose) and commit `kit2d/` (code + fonts only, no renders,
  no `tts/`) along with a short `kit2d/README.md`. If it exists, copy it to a work folder and reuse it;
  improve and commit the shared `lib/` when you extend it.
- Before publishing, look at frames from the final mp4 (characters complete, text readable, no
  clipped bubbles, nothing off-frame).

## Setup in a fresh workspace
```
pip install --break-system-packages bpy kokoro-onnx soundfile scipy pillow librosa
mkdir -p kit/tts
curl -L -o kit/tts/model.onnx  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o kit/tts/voices.npz  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
Never commit `tts/` (the model is >100 MB).

## Render budget
Style B renders in minutes; Style A is the slow one.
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
4. Append a line to `episodes/LOG.md`: date, EP number, style (3D/2D), title, premise, YouTube URL,
   TikTok status. Commit and push (`git pull --rebase` first: the other daily run may have pushed).
5. Two runs a day share the repo: take the EP number from the freshly pulled LOG.md right before
   committing the video; if it is taken, use the next one.
6. YouTube via Windsor has had a daily upload cap. If `upload_video` fails for a quota/daily-limit
   reason, do not retry in a loop: log it as `NOT UPLOADED — <reason>; file ready at episodes/<file>`
   and tell the user.
