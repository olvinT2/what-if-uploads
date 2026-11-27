"""Master timeline for Episode 01 (30 fps). Single source of truth for edit, VO, SFX and subtitles."""
FPS = 30
# scene: (rendered frames, total frames in edit)
SCENES = [("s1", 240, 240), ("s2", 330, 330), ("s3", 360, 360), ("s4", 360, 360),
          ("s5", 390, 390), ("s6", 330, 330), ("s7", 420, 480)]
START = {}
_t = 0
for _n, _r, _tot in SCENES:
    START[_n] = _t
    _t += _tot
TOTAL = _t          # 2490 frames = 83.0 s

# narration: key -> (scene, local frame where the line starts)
VO = {"s1": ("s1", 12), "s2a": ("s2", 36), "s2b": ("s2", 218), "s3a": ("s3", 78), "s3b": ("s3", 162),
      "s4a": ("s4", 18), "s4b": ("s4", 285), "s5a": ("s5", 177), "s5b": ("s5", 306), "s6a": ("s6", 8),
      "s6b": ("s6", 270), "s7a": ("s7", 18), "s7b": ("s7", 309), "s7c": ("s7", 350)}


def g(scene, local):
    """global frame (0-based) of a scene-local frame (1-based)."""
    return START[scene] + local - 1


def sec(scene, local):
    return g(scene, local) / FPS
