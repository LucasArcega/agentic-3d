"""Compare fixed 160 px/m facial crops. Run after validate.horus_face.json."""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from canny_lines import compare
from item_pairs import pairs

# The 1200 x 2640 sheet is centred at 7.8875 m. A 3 m square at z=12.7 starts at row 310.
BOXES = {
    "front": [118, 151, 379, 313],
    "left": [178, 164, 428, 316],
    "right": [54, 182, 309, 346],
}


def measure(folder):
    scores = {}
    for view, box in BOXES.items():
        ref = Path(__file__).parent / "360" / "horus" / f"horus_statue.{view}.hi.png"
        out = folder / (view + "_face")
        out.mkdir(exist_ok=True)
        with Image.open(ref) as sheet:
            assert sheet.size == (1200, 2640)
            sheet.crop((360, 310, 840, 790)).save(out / "ref.png")
        render = folder / (view + "_desktop.png")
        with Image.open(render) as frame:
            assert frame.size == (480, 480)
        pairs(out / "ref.png", render, {"face": box}, out, side=420)
        scores[view] = compare(out / "ref.png", render, {"face": box}, out)["face"]
    scores["mean_f1"] = sum(x["f1"] for x in scores.values()) / len(scores)
    (folder / "face_scores.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")
    print(scores)


if __name__ == "__main__":
    measure(Path(sys.argv[1]))
