#!/usr/bin/env python3
"""Rules A and B agree within tolerance 1e-6."""

from __future__ import annotations

import os
import tempfile
import unittest
from math import cos, pi, sin

import numpy as np

from lss_gear import (
    gear_singularity_pattern_ring_6,
    gear_singularity_pattern_ring_7,
)
from lss_gear.vtk_io import read_vtk_with_attribute, write_vtk_with_attribute

TOL = 1e-6
TEETH_OUTER = 11
TEETH_INNER = 5
RATIO = 0.6
ROTATION = 0


def _half_pitch_rotate(verts: np.ndarray, teeth_inner: int) -> np.ndarray:
    angle = pi / teeth_inner
    c = cos(angle)
    s = sin(angle)
    out = verts.copy()
    x = verts[:, 0]
    y = verts[:, 1]
    out[:, 0] = x * c - y * s
    out[:, 1] = x * s + y * c
    return out


class RulesABTests(unittest.TestCase):
    def test_plus_two_coincide_minus_two_half_pitch(self):
        va, _fa, ia = gear_singularity_pattern_ring_6(
            TEETH_OUTER, TEETH_INNER, RATIO, ROTATION, ROTATION)
        vb, _fb, ib = gear_singularity_pattern_ring_7(
            TEETH_OUTER, TEETH_INNER, RATIO, ROTATION, ROTATION)
        self.assertTrue(np.array_equal(ia, ib))
        pos_a = va[ia == 2]
        pos_b = vb[ib == 2]
        neg_a = va[ia == -2]
        neg_b = vb[ib == -2]
        self.assertLess(float(np.max(np.abs(pos_a - pos_b))), TOL)
        neg_b_rot = _half_pitch_rotate(neg_b, TEETH_INNER)
        self.assertLess(float(np.max(np.abs(neg_a - neg_b_rot))), TOL)

    def test_plus_two_radius_is_base_circle_inner(self):
        from lss_gear.gear_sing import get_radius

        va, _fa, ia = gear_singularity_pattern_ring_6(
            TEETH_OUTER, TEETH_INNER, RATIO, ROTATION, ROTATION)
        _po, tip_o, _bo, root_o = get_radius(TEETH_OUTER, 1, 20)
        _pi, tip_i, base_i, _ri = get_radius(TEETH_INNER, 1, 20)
        outer_scale = 1.0 / tip_o
        root_o_n = root_o * outer_scale
        inner_scale = RATIO * root_o_n / tip_i
        base_inner_n = base_i * inner_scale
        radii = np.linalg.norm(va[ia == 2][:, :2], axis=1)
        self.assertLess(float(np.max(np.abs(radii - base_inner_n))), TOL)

    def test_rule_a_writes_vtk_with_indices(self):
        va, fa, ia = gear_singularity_pattern_ring_6(
            TEETH_OUTER, TEETH_INNER, RATIO, ROTATION, ROTATION)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "rule_a.vtk")
            write_vtk_with_attribute(path, va, fa, ia, "curl")
            rv, rc, rp = read_vtk_with_attribute(path)
            self.assertEqual(rv.shape[0], va.shape[0])
            self.assertTrue(np.allclose(rv, va, atol=TOL))
            self.assertTrue(np.array_equal(rp.astype(int), ia))
            self.assertTrue(set(rp.astype(int)).issuperset({-2, 2}))


if __name__ == "__main__":
    unittest.main()
