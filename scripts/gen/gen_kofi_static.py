"""The Ko-Fi button's resting picture: the gold-bar stack of its hover animation, the frame with the glint (owner
2026-12-19: "слитки золота в статичном состоянии тоже, поблескивающие" — the resting cup did not match the gold
stack its hover plays). From icons/ui/gothic/gold_stack_sparkle.png (APNG) frame GLINT -> icon_kofi_gold.png.

    python scripts/gen/gen_kofi_static.py
"""
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(ROOT)
from patch.atomic_write import atomic_open  # noqa: E402

SRC = os.path.join(ROOT, "icons", "ui", "gothic", "gold_stack_sparkle.png")
OUT = os.path.join(ROOT, "icons", "ui", "gothic", "icon_kofi_gold.png")
GLINT = 2                   # the frame where the star glint sits on the top bar


def main():
    anim = Image.open(SRC)
    anim.seek(GLINT)
    frame = anim.convert("RGBA")
    with atomic_open(OUT, "wb") as f:
        frame.save(f, format="PNG")
    print(f"frame {GLINT} of {anim.n_frames} -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
