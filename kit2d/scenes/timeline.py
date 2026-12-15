"""EP21 master timeline (seconds, 30 fps). Single source of truth for scenes, VO, bubbles, captions."""
FPS = 30
EP = 21
SCENES = [("s1", 7.0), ("s2", 8.0), ("s3", 9.0), ("s4", 8.5), ("s5", 8.5), ("s6", 11.0)]
START = {}
_t = 0.0
for _n, _d in SCENES:
    START[_n] = _t
    _t += _d
TOTAL = _t
DUR = dict(SCENES)

# narration key -> (scene, local start s)
VO = {"s1": ("s1", 0.35), "s2": ("s2", 0.3), "s3a": ("s3", 0.3), "s3b": ("s3", 4.3), "s4a": ("s4", 0.3),
      "s4b": ("s4", 2.9), "s5a": ("s5", 0.3), "s5b": ("s5", 2.3), "s6a": ("s6", 0.3), "s6b": ("s6", 2.5)}

# caption colouring per VO line: (yellow keywords, red keywords)
CAP_KEYS = {"s1": (("talk?",), ()), "s2": ((), ("snitches",)), "s3a": (("homework.",), ()),
            "s3b": (("backpack.",), ()), "s4a": (("online,", "blows", "up."), ()), "s4b": (("three", "million"), ()),
            "s5a": (("agent.",), ()), "s5b": (("ninety", "percent"), ("ten",)), "s6a": (("owns", "house,"), ()),
            "s6b": ((), ("doghouse.",))}

# speech bubbles: (scene, who, text, t0, t1, x, y, tail_x, tail)
BUBBLES = [
    ("s1", "dog", "Morning.\nWe need to talk.", 3.0, 6.6, 330, 820, -60, (-1, 1)),
    ("s2", "dog", "He hasn't brushed his\nteeth in 3 days.", 2.4, 5.0, 620, 480, 170, (1, 1)),
    ("s2", "mom", "THREE DAYS?!", 5.1, 7.8, 330, 500, -90, (-1, 1)),
    ("s3", "teacher", "Where's your\nhomework?", 0.5, 2.6, 330, 545, -80, (-1, 1)),
    ("s3", "boy", "My dog ate it!", 2.7, 4.3, 790, 560, 0, (0, 1)),
    ("s3", "dog", "I have NEVER eaten\nhomework in my life.", 5.9, 8.8, 520, 560, 0, (0, 1)),
    ("s4", "dog", "Like and subscribe,\nhumans.", 5.4, 8.3, 600, 470, -40, (0, 1)),
    ("s5", "agent", "My client wants\n90 percent.", 1.0, 3.7, 420, 430, -80, (-1, 1)),
    ("s5", "dog", "Pleasure doing\nbusiness, kid.", 6.9, 8.5, 720, 450, 40, (0, 1)),
    ("s6", "dog", "Night night,\nbuddy!", 4.3, 6.9, 470, 330, -40, (0, 1)),
]

TITLE_T = 7.0   # s6-local time of the end title


def g(scene, local):
    return START[scene] + local
