"""Episode narration: LINES (subtitles) + SPOKEN (what the voice reads) -> audio/vo/*.wav"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))

LINES = {
    "s1": "What if your dog woke up one day and could talk?",
    "s2": "Day one, he snitches on you at breakfast.",
    "s3a": "At school, you say the dog ate your homework.",
    "s3b": "Problem is, he was in your backpack.",
    "s4a": "So you put him online, and he blows up.",
    "s4b": "Three million followers in one week!",
    "s5a": "Then he gets an agent.",
    "s5b": "Ninety percent for the dog. Ten for you.",
    "s6a": "A month later, the dog owns the house,",
    "s6b": "and you sleep in the doghouse.",
}

SPOKEN = {
    "s1": "What if your dog woke up one day... and could TALK?",
    "s2": "Day one... he snitches on you at breakfast!",
    "s3b": "Problem is... he was in your backpack!",
    "s4a": "So you put him online... and he BLOWS UP!",
    "s5a": "Then... he gets an agent.",
    "s5b": "Ninety percent for the dog... ten for you!",
    "s6a": "A month later... the dog owns the house...",
    "s6b": "and you sleep... in the doghouse!",
}

if __name__ == "__main__":
    from voice import synth_all
    synth_all(LINES, SPOKEN, os.path.join(ROOT, "audio", "vo"), os.path.join(ROOT, "tts"))
