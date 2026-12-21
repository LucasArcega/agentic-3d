import unittest
from collections import Counter

import numpy as np

from tools.organic_surface import rings, refine
from tools.facial_landmarks import measure


class OrganicTests(unittest.TestCase):
    def test_closed_oriented(self):
        for kind, rows in [
            ("loft", [[0,0,0,1,2,1],[0,-1,0,1,1,1],[0,-2,-1,.3,.5,.4]]),
            ("sweep", [[0,0,0,.1],[0,1,0,.15],[.5,2,.2,.06]])
        ]:
            v, f = rings(dict(kind=kind, rows=rows))
            edges = Counter((i,j) for face in f for i,j in zip(face, face[1:]+face[:1]))
            self.assertTrue(all(a != b and n == edges[b,a] == 1 for (a,b), n in edges.items()))
            self.assertEqual(len(v)-len(edges)//2+len(f), 2)
            self.assertTrue(np.isfinite(v).all())
            self.assertGreater(sum(np.dot(v[face[0]], np.cross(v[b], v[c]))
                                   for face in f for b,c in zip(face[1:], face[2:])), 0)

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            rings(dict(kind="loft", rows=[[0,0,0,1,1,1],[0,1,0,1,1,1]]))
        with self.assertRaises(ValueError):
            rings(dict(kind="sweep", rows=[[0,0,0,.1],[1,0,0,-.1]]))

    def test_mirrored_groove(self):
        v = [[1,.5,0],[-1,.5,0],[0,.5,0],[1.25,.5,0]]
        a = refine(v, [[0,0,1]]*4, [dict(path=[[1,0,0],[1,1,0]], mirror=True, radius=.5, depth=-.08)])
        np.testing.assert_allclose(a[:,2], [-.08,-.08,0,-.04])

    def test_registered_points(self):
        r = dict(view="front", size=[120,120], face_width=100, points={"a":[10,20],"b":[50,20]}, segments=[["a","b"]])
        s = dict(r, points={"a":[13,24],"b":[50,20]})
        self.assertAlmostEqual(measure(r,s)["mean_error_pct"], 2.5)
        self.assertEqual(measure(r,s)["a-b"][0], 40)
        for change in (dict(view="back"),dict(size=[20,30]),dict(points={}),dict(points={"a":[-1,0],"b":[2,3]})):
            with self.assertRaises(ValueError):
                measure(r, dict(s, **change))
