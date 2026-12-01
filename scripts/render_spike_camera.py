"""Prepare the homepage camera image from the verified legacy mirror."""

import os
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "imagery" / "spike-camera.webp"


def main():
    instance = Path(os.environ.get("YZF_INSTANCE_DIR", ROOT / "instance" / "brain-inspired"))
    mirror = Path(os.environ.get("YZF_LEGACY_MEDIA_DIR", instance / "legacy-media"))
    with Image.open(mirror / "images" / "Spike Camera.png") as source:
        image = source.convert("RGBA")
    bounds = image.getchannel("A").getbbox()
    if bounds is None:
        raise ValueError("The camera image is fully transparent.")
    left, top, right, bottom = bounds
    image = image.crop((left - 8, top - 8, right + 8, bottom + 8))
    image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
    image.save(OUTPUT, format="WEBP", quality=90, method=6)


if __name__ == "__main__":
    main()
