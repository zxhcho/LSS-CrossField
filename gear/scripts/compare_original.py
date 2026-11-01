#!/usr/bin/env python3
"""Fixed-parameter check: 11 outer teeth, 5 inner teeth, ratio 0.6, rotation 0. Tolerance 1e-6."""

from __future__ import annotations

from math import cos, pi, sin

import numpy as np

from lss_gear import (
    gear_singularity_pattern_ring_6,
    gear_singularity_pattern_ring_7,
)

TOL = 1e-6
TEETH_OUTER = 11
TEETH_INNER = 5
RATIO = 0.6
ROTATION = 0


def half_pitch_rotate(verts: np.ndarray, teeth_inner: int) -> np.ndarray:
    angle = pi / teeth_inner
    c = cos(angle)
    s = sin(angle)
    out = verts.copy()
    x = verts[:, 0]
    y = verts[:, 1]
    out[:, 0] = x * c - y * s
    out[:, 1] = x * s + y * c
    return out


def check_ab() -> None:
    va, _fa, ia = gear_singularity_pattern_ring_6(
        TEETH_OUTER, TEETH_INNER, RATIO, ROTATION, ROTATION)
    vb, _fb, ib = gear_singularity_pattern_ring_7(
        TEETH_OUTER, TEETH_INNER, RATIO, ROTATION, ROTATION)
    if not np.array_equal(ia, ib):
        raise SystemExit("Rules A and B do not share the same index set")
    pos_err = float(np.max(np.abs(va[ia == 2] - vb[ib == 2])))
    neg_b_rot = half_pitch_rotate(vb[ib == -2], TEETH_INNER)
    neg_err = float(np.max(np.abs(va[ia == -2] - neg_b_rot)))
    print(f"A/B +2 max absolute error: {pos_err}")
    print(f"A/B -2 max absolute error after half-tooth alignment: {neg_err}")
    if pos_err >= TOL or neg_err >= TOL:
        raise SystemExit(f"A/B disagreement exceeds tolerance {TOL}")


def main() -> None:
    check_ab()
    print("compare_original.py passed")


if __name__ == "__main__":
    main()
