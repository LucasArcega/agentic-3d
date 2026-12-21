"""Extract a midpoint inspection frame after encoding, using the measured duration."""
import argparse
import math
from pathlib import Path
import shutil
import subprocess


def extract(movie, out):
    ffmpeg = Path(shutil.which("ffmpeg") or "C:/ffmpeg/ffmpeg.exe")
    probe = shutil.which("ffprobe") or str(ffmpeg.with_name("ffprobe" + ffmpeg.suffix))
    duration = float(subprocess.check_output([probe, "-v", "error", "-show_entries", "format=duration",
                                               "-of", "csv=p=0", str(movie)]))
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("video has no measurable duration")
    if out.suffix.lower() != ".png" or out.resolve() == movie.resolve():
        raise ValueError("choose a separate PNG output")
    out.parent.mkdir(exist_ok=True, parents=True)
    subprocess.run([str(ffmpeg), "-nostdin", "-n", "-loglevel", "error", "-ss", str(duration / 2), "-i",
                    str(movie), "-frames:v", "1", str(out)], check=True)
    if not out.exists() or not out.stat().st_size:
        raise RuntimeError("no frame at midpoint")
    print(f"{duration / 2:.3f}s of {duration:.3f}s -> {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    extract(args.video, args.output)
