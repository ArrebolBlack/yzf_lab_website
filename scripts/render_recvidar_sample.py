"""Build the homepage sample from the mirrored recVidarReal2019 car animation."""

import os
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "public" / "imagery" / "recvidar-car-sequence.webp"
FRAME_INDICES = (33, 66, 133)
GUTTER = 8


def main():
    instance = Path(os.environ.get("YZF_INSTANCE_DIR", ROOT / "instance" / "brain-inspired"))
    mirror = Path(os.environ.get("YZF_LEGACY_MEDIA_DIR", instance / "legacy-media"))
    with Image.open(mirror / "images" / "dataset_image" / "car-100kmh.gif") as recording:
        width, height = recording.size
        panel_width = len(FRAME_INDICES) * width + (len(FRAME_INDICES) - 1) * GUTTER
        panel = Image.new("RGB", (panel_width, height), (248, 247, 242))
        for column, frame_index in enumerate(FRAME_INDICES):
            recording.seek(frame_index)
            panel.paste(recording.convert("RGB"), (column * (width + GUTTER), 0))
        panel.save(OUTPUT, format="WEBP", lossless=True, method=6)


if __name__ == "__main__":
    main()
