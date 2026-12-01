"""Encode the published car reconstruction for the homepage (requires FFmpeg)."""

import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
IMAGERY = ROOT / "public" / "imagery"
# The pinned GIF declares 200 frames. Its final frame has an incomplete LZW stream.
COMPLETE_FRAMES = 199
FRAME_DURATION_MS = 20
POSTER_FRAME = 34  # One-based, matching the first image on the site's annotated frame strip.


def main():
    instance = Path(os.environ.get("YZF_INSTANCE_DIR", ROOT / "instance" / "brain-inspired"))
    mirror = Path(os.environ.get("YZF_LEGACY_MEDIA_DIR", instance / "legacy-media"))
    source = mirror / "images" / "dataset_image" / "car-100kmh.gif"

    with tempfile.TemporaryDirectory(dir=IMAGERY) as work, Image.open(source) as recording:
        video = Path(work) / "recvidar-car.mp4"
        poster = Path(work) / "recvidar-car-poster.webp"
        width, height = recording.size
        command = [
            "ffmpeg", "-nostdin", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
            "-framerate", str(1000 // FRAME_DURATION_MS), "-i", "pipe:0",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "slow", "-crf", "23", "-threads", "2",
            "-movflags", "+faststart", str(video),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            with encoder.stdin as stream:
                for index in range(COMPLETE_FRAMES):
                    recording.seek(index)
                    if recording.info.get("duration") != FRAME_DURATION_MS:
                        raise ValueError(f"Unexpected frame duration at frame {index + 1}")
                    frame = recording.convert("RGB")
                    stream.write(frame.tobytes())
                    if index + 1 == POSTER_FRAME:
                        frame.save(poster, format="WEBP", lossless=True, method=6)
            if encoder.wait():
                raise subprocess.CalledProcessError(encoder.returncode, command)
        video.replace(IMAGERY / video.name)
        poster.replace(IMAGERY / poster.name)


if __name__ == "__main__":
    main()
