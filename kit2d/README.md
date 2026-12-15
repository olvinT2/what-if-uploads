# WHAT IF? — Style B (flat 2D cartoon) kit

Procedural flat-vector pipeline for the 2D episodes (first built for EP21 "What If Your Dog Could Talk?",
look matched to EP16). Shapes are drawn with **pycairo** (anti-aliased), text with **PIL** (variable Inter at
weight 800–900 with thick strokes), frames are piped straight into ffmpeg. No 3D, no image generation,
no stock art. A 52 s episode renders in about a minute on 2 CPU cores.

```
pip install --break-system-packages pycairo pillow numpy scipy soundfile kokoro-onnx
```

## Layout
```
lib/draw.py      Frame (cairo surface; Frame.text() draws text immediately, so draw order = layering and
                 camera transforms apply), shapes (ellipse, rrect, poly, line/curve with dark outline),
                 gradients, glows, soft shadows, camera() zoom/pan context, shake(), easing, pop(), blink()
lib/chars.py     person() / bust() — big-head teens & adults: looks HERO (blue-hoodie lead), MOM, DAD,
                 TEACHER, KID_A, KID_B (+ any dict: skin, hair, hair_style short|long|bun|buzz,
                 top, top_style hoodie|shirt|cardigan|suit, pants, shoes, sole, glasses, beard, earrings);
                 arms=((upper, fore), (upper, fore)) in degrees from straight down; eyes open|wide|half|
                 happy|closed|sleep|dot; mouth smile|grin|open|o|flat|frown|scream; talk=0..1 lip-flap;
                 brows up|angry|worried|smug; sweat; hold=callback(ctx, hx, hy, side) for props.
                 dog() / dog_head() — sitting cartoon dog, outfits collar|tie|bowtie|suit|robe|sunglasses|tophat,
                 paw_up + hold. head() for a head on its own. talk_curve() for mouth flaps.
lib/bg.py        room() + props: window, shelf, lamp, poster, plant, bed/bed_front, table, bowl, mug, desk,
                 chalkboard, backpack (back/front so things can pop out), ring_light, phone, chair_back,
                 frame, clock, stars, house/window_front, fence, doghouse (+front), grass. FLOOR = 1230.
lib/ui.py        house typography: series_mark, pill (green GOOD / red BAD / gold GOLD outline), bubble
                 (white rounded speech bubble with tail, pop in/out), captions (Inter 900, white + dark
                 stroke, 1–3 words popping in word by word, yellow/red keywords), title_card, flash,
                 floater (+1 style), heart, vignette
lib/voice.py     narration: Kokoro am_fenrir @ 1.15, to_phonemes() + FIX_WORDS ("meme" = "meem")
lib/sound.py     synthesized instruments + SFX from kit/scenes/build_audio.py, plus talk_blips (gibberish
                 character voices), bark, coin_rush, stamp, pen_scribble
fonts/Inter.ttf  (SIL Open Font License)
scenes/          the EP21 episode, as the template for the next one:
  timeline.py    SCENES (name, seconds), VO placement, caption keywords, BUBBLES, title time
  narration.py   LINES (subtitles) + SPOKEN (what the voice reads)
  episode.py     one draw function per scene: s1(t) ... s6(t) -> Frame (t = scene-local seconds)
  render.py      renders/<scene>.mp4 (resumable: one scene per call, `--force` to redo)
  build_audio.py music + SFX + VO mix -> audio/mix.wav
  compose.py     concat scenes + mux -> output/EP<NN>.mp4
```

## Make an episode
```
cp -r kit2d /work/epNN && cd /work/epNN && ln -s /path/to/kit/tts tts     # Kokoro model (never commit)
# edit scenes/timeline.py, narration.py, episode.py (+ build_audio.py cues)
cd scenes
python3 narration.py          # writes audio/vo/*.wav + vo_lengths.json (episode.py reads the lengths)
python3 render.py s1          # ... one scene per call, or no args = all missing scenes
python3 build_audio.py
python3 compose.py            # -> output/EPNN.mp4
```

## House framing notes
- Indoor scenes are drawn in a 1080×1920 "stage" and wrapped in `stage(ctx)` (zoom 1.12, pushed down 110 px)
  so characters fill the frame and captions sit on the empty floor at y ≈ 1560, clear of faces.
- Keep heads around y 650–1000 (stage coords), bubbles above heads (y 430–600) and away from wall text,
  pills at y 165/255, series mark at y 70.
- Fictional brands/UIs only; finance figures approximate with a "not financial advice" note when relevant.
- Before publishing, pull frames from the final mp4 and look at them.
