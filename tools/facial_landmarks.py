"""Compare manually identified homologous points on registered face views."""
import argparse
import json
import math
from pathlib import Path


def measure(reference, sample):
    if reference["size"] != sample["size"] or reference["view"] != sample["view"]:
        raise ValueError("View and registered image size must match")
    width = reference["face_width"]
    if not math.isfinite(width) or width <= 0:
        raise ValueError("Invalid reference width")
    points = reference["points"]
    observed = sample["points"]
    if not points or set(points) != set(observed):
        raise ValueError("Use the same visible points in both images")
    for x, y in [*points.values(), *observed.values()]:
        if not (0 <= x < reference["size"][0] and 0 <= y < reference["size"][1]):
            raise ValueError("Point outside image")
    offsets = {key: [observed[key][i]-v for i, v in enumerate(pt)] for key, pt in points.items()}
    errors = {key: math.hypot(*delta) for key, delta in offsets.items()}
    result = dict(offsets_px=offsets, worst=max(errors, key=errors.get),
                  mean_error_pct=100*sum(errors.values())/(len(errors)*width))
    for a, b in reference.get("segments", []):
        result[a+"-"+b] = [math.dist(group[a], group[b]) for group in (points, observed)]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    data = json.loads(args.annotations.read_text(encoding="utf8"))
    results = {key: measure(data["reference"], sample) for key, sample in data["samples"].items()}
    report = json.dumps(results, indent=2, allow_nan=False)
    if args.out:
        args.out.write_text(report + "\n", encoding="utf8")
    print(report)


if __name__ == "__main__":
    main()
