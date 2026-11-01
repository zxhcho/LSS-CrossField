from math import pi, cos, sin
import numpy as np


def get_radius(teeth, module, pressureAngle):
    pressureAngleRad = pressureAngle * pi / 180
    pitchRadius = module * teeth / 2
    tipRadius = pitchRadius + module
    baseRadius = pitchRadius * cos(pressureAngleRad)
    rootRadius = pitchRadius - 1.25*module
    return pitchRadius, tipRadius, baseRadius, rootRadius


def rotate_sing(rotate_angle,
                sing_verts):
    if rotate_angle == 0:
        return sing_verts
    else:
        n_sing = sing_verts.shape[0]
        angle_rad = rotate_angle * pi / 180
        cos_angle = cos(angle_rad)
        sin_angle = sin(angle_rad)
        for i in range(n_sing):
            x = sing_verts[i, 0]
            y = sing_verts[i, 1]
            sing_verts[i, 0] = x * cos_angle - y * sin_angle
            sing_verts[i, 1] = x * sin_angle + y * cos_angle
        return sing_verts


def gear_singularity_pattern_ring_6(
        teeth_outer: int,
        teeth_inner: int,
        ratio: float,
        rotate_angle_outer: int,
        rotate_angle_inner: int,
        pressureAngle: float = 20,
        module: int = 1):

    pitchRadius_outer, tipRadius_outer, baseRadius_outer, rootRadius_outer = get_radius(
        teeth_outer, module, pressureAngle)
    pitchRadius_inner, tipRadius_inner, baseRadius_inner, rootRadius_inner = get_radius(
        teeth_inner, module, pressureAngle)

    # normalize the radius by tipRadius
    outer_scale_ratio = 1.0/tipRadius_outer
    tipRadius_outer *= outer_scale_ratio
    baseRadius_outer *= outer_scale_ratio
    rootRadius_outer *= outer_scale_ratio

    inner_scale_ratio = ratio * rootRadius_outer/tipRadius_inner
    baseRadius_inner *= inner_scale_ratio
    rootRadius_inner *= inner_scale_ratio
    tipRadius_inner = ratio * rootRadius_outer

    sing_index = [-2, 2]
    n_sing_pattern = len(sing_index)
    n_sing = teeth_inner*n_sing_pattern
    sing_curl = np.tile(sing_index, (teeth_inner, 1)).flatten()
    sing_faces = np.arange(n_sing).reshape(-1, 1)

    singRadiusPos_inner = baseRadius_inner
    singRadiusNeg_inner = (0.6*rootRadius_outer + 0.4 * tipRadius_inner)
    sing_verts_inner = np.zeros(
        (teeth_inner * n_sing_pattern, 3), dtype=np.float32)
    for i in range(teeth_inner):
        Angle = 2*pi * (i+0.75) / teeth_inner
        sing_verts_inner[2*i, 0] = singRadiusNeg_inner * cos(Angle)
        sing_verts_inner[2*i, 1] = singRadiusNeg_inner * sin(Angle)
        sing_verts_inner[2*i+1, 0] = singRadiusPos_inner * cos(Angle)
        sing_verts_inner[2*i+1, 1] = singRadiusPos_inner * sin(Angle)
    # rotate the singularity verts by rotate_angle along Z-axis
    sing_verts_inner = rotate_sing(rotate_angle_inner, sing_verts_inner)

    return sing_verts_inner, sing_faces, sing_curl


def gear_singularity_pattern_ring_7(
        teeth_outer: int,
        teeth_inner: int,
        ratio: float,
        rotate_angle_outer: int,
        rotate_angle_inner: int,
        pressureAngle: float = 20,
        module: int = 1):

    pitchRadius_outer, tipRadius_outer, baseRadius_outer, rootRadius_outer = get_radius(
        teeth_outer, module, pressureAngle)
    pitchRadius_inner, tipRadius_inner, baseRadius_inner, rootRadius_inner = get_radius(
        teeth_inner, module, pressureAngle)

    # normalize the radius by tipRadius
    outer_scale_ratio = 1.0/tipRadius_outer
    tipRadius_outer *= outer_scale_ratio
    baseRadius_outer *= outer_scale_ratio
    rootRadius_outer *= outer_scale_ratio

    inner_scale_ratio = ratio * rootRadius_outer/tipRadius_inner
    baseRadius_inner *= inner_scale_ratio
    rootRadius_inner *= inner_scale_ratio
    tipRadius_inner = ratio * rootRadius_outer

    sing_index = [-2, 2]
    n_sing_pattern = len(sing_index)
    n_sing = teeth_inner*n_sing_pattern
    sing_curl = np.tile(sing_index, (teeth_inner, 1)).flatten()
    sing_faces = np.arange(n_sing).reshape(-1, 1)

    singRadiusPos_inner = baseRadius_inner
    singRadiusNeg_inner = (0.6*rootRadius_outer + 0.4 * tipRadius_inner)
    sing_verts_inner = np.zeros(
        (teeth_inner * n_sing_pattern, 3), dtype=np.float32)
    for i in range(teeth_inner):
        AngleNeg = 2*pi * (i+0.25) / teeth_inner
        AnglePos = 2*pi * (i+0.75) / teeth_inner
        sing_verts_inner[2*i, 0] = singRadiusNeg_inner * cos(AngleNeg)
        sing_verts_inner[2*i, 1] = singRadiusNeg_inner * sin(AngleNeg)
        sing_verts_inner[2*i+1, 0] = singRadiusPos_inner * cos(AnglePos)
        sing_verts_inner[2*i+1, 1] = singRadiusPos_inner * sin(AnglePos)
    # rotate the singularity verts by rotate_angle along Z-axis
    sing_verts_inner = rotate_sing(rotate_angle_inner, sing_verts_inner)

    return sing_verts_inner, sing_faces, sing_curl
