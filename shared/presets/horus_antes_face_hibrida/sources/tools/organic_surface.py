"""Section lofts, transported sweeps and compact sculpt strokes. Coordinates are local metres."""
import numpy as np


def spline(rows, steps):
    """Interpolate knots with cubic Bezier spans and centred end tangents."""
    a = np.asarray(rows, dtype=float)
    if a.ndim != 2 or len(a) < 2 or not np.isfinite(a).all() or not 1 <= steps <= 64:
        raise ValueError("Expected finite section rows and 1..64 subdivisions")
    tangents = np.gradient(a, axis=0)
    t = np.arange(steps)[:, None] / steps
    s = 1 - t
    spans = []
    for p, q, u, v in zip(a, a[1:], tangents, tangents[1:]):
        spans.append(s**3*p + 3*s*s*t*(p+u/3) + 3*s*t*t*(q-v/3) + t**3*q)
    return np.vstack([*spans, a[-1:]])


def unit(v):
    length = np.linalg.norm(v)
    if length < 1e-9:
        raise ValueError("Coincident or reversing path knots")
    return v / length


def rings(spec):
    """Return a closed control mesh. Section order fixes the winding."""
    n = spec.get("sides", 24)
    if not 6 <= n <= 256:
        raise ValueError("Use 6..256 sides")
    theta = np.arange(n) * (2*np.pi/n)
    c, s = np.cos(theta), np.sin(theta)
    rows = spline(spec["rows"], spec.get("steps", 4))
    if np.any(rows[:, 3:] <= 0):
        raise ValueError("Radii must stay positive between knots")
    loops = []
    if spec["kind"] == "loft":
        if np.any(np.diff(rows[:, 1]) >= 0):
            raise ValueError("Loft stations must advance along -Y")
        for x, y, z, rx, top, bottom in rows:
            loops.append(np.column_stack((x + rx*c, np.full(n, y), z + s*np.where(s >= 0, top, bottom))))
    elif spec["kind"] == "sweep":
        u = None
        for row, tangent in zip(rows, np.gradient(rows[:, :3], axis=0)):
            axis = unit(tangent)
            if u is None:
                u = np.eye(3)[np.argmin(abs(axis))]
            u = unit(u - axis*np.dot(u, axis))
            v = np.cross(axis, u)
            loops.append(row[:3] + row[3]*(np.outer(c, u) + np.outer(s, v)))
    else:
        raise ValueError("Expected loft or sweep")
    verts = np.vstack(loops)
    faces = []
    for k in range(len(loops)-1):
        for j in range(n):
            a, b = k*n+j, k*n+(j+1)%n
            faces.append((a, b, b+n, a+n))
    faces += [tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))]
    return verts, faces


def refine(vertices, normals, strokes):
    """Compact cubic falloff along polylines. Evaluate all distances on the original surface."""
    vertices = np.asarray(vertices, dtype=float)
    offset = np.zeros(len(vertices))
    for brush in strokes:
        points = np.asarray(brush["path"], dtype=float)
        radius, depth = brush["radius"], brush["depth"]
        if not radius > 0 or not np.isfinite([radius, depth]).all() or points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
            raise ValueError("Expected finite stroke, positive radius and XYZ points")
        for sign in (1, -1) if brush.get("mirror") else (1,):
            line = points * [sign, 1, 1]
            inside = ((vertices >= line.min(axis=0)-radius) & (vertices <= line.max(axis=0)+radius)).all(axis=1)
            local = vertices[inside]
            distance = np.linalg.norm(local-line[0], axis=1)
            for a, b in zip(line, line[1:]):
                ab = b-a
                t = np.clip(((local-a) @ ab) / max(ab@ab, 1e-14), 0, 1)
                distance = np.minimum(distance, np.linalg.norm(local-a-t[:, None]*ab, axis=1))
            x = np.clip(1-distance/radius, 0, 1)
            offset[inside] += depth*x*x*(3-2*x)
    return vertices + offset[:, None]*np.asarray(normals)
