from math import pi, cos
import cadquery as cq
from geargen.profile import involuteProfile


def get_radius(teeth, module, pressureAngle):
    pressureAngleRad = pressureAngle * pi / 180
    pitchRadius = module * teeth / 2
    tipRadius = pitchRadius + module
    baseRadius = pitchRadius * cos(pressureAngleRad)
    rootRadius = pitchRadius - 1.25*module
    return pitchRadius, tipRadius, baseRadius, rootRadius


def create_ring_gear(
    module: float,
    outer_teeth: int,
    inner_teeth: int,
    height: float,
    pressureAngle: float = 20.0,
    ratio=0.5,
    outer_angle=0.0,
    inner_angle=0.0,
) -> cq.Workplane:
    """
    Creates a 3D ring gear with both outer and inner teeth.

    Args:
        module (float): Gear module for both sets of teeth.
        outer_teeth (int): Number of teeth on the outside.
        inner_teeth (int): Number of teeth on the inside.
        height (float): The thickness (extrusion height) of the gear.
        pressureAngle (float, optional): Pressure angle in degrees. Defaults to 20.0.

    Returns:
        cq.Workplane: A CadQuery Workplane object containing the final 3D gear.
    """
    # 1. Generate the outer gear profile
    outer_wire = involuteProfile(
        module=module,
        teeth=outer_teeth,
        pressureAngle=pressureAngle,
        internal=False
    )
    outer_pitchRadius, outer_tipRadius, outer_baseRadius, outer_rootRadius = get_radius(
        outer_teeth, module, pressureAngle)

    # 2. Extrude it into a solid 3D object
    outer_ratio = 1.0/outer_tipRadius
    outer_rootRadius *= outer_ratio

    outer_wp = cq.Workplane(obj=outer_wire).toPending()
    outer_solid = outer_wp.extrude(height/outer_ratio).val()
    outer_solid = outer_solid.scale(outer_ratio)
    outer_solid = outer_solid.rotate((0, 0, 0), (0, 0, 1), outer_angle)

    # 3. Generate the inner gear profile
    inner_wire = involuteProfile(
        module=module,
        teeth=inner_teeth,
        pressureAngle=pressureAngle,
        internal=False
    )
    inner_pitchRadius, inner_tipRadius, inner_baseRadius, inner_rootRadius = get_radius(
        inner_teeth, module, pressureAngle)

    # 4. Extrude the inner profile to create a "cutter" object
    inner_ratio = ratio * outer_rootRadius/inner_tipRadius

    inner_tipRadius *= inner_ratio

    inner_wp = cq.Workplane(obj=inner_wire).toPending()
    inner_cutter = inner_wp.extrude(height/inner_ratio).val()
    inner_cutter = inner_cutter.scale(inner_ratio)
    inner_cutter = inner_cutter.rotate((0, 0, 0), (0, 0, 1), inner_angle)

    # 5. Subtract the inner solid from the outer solid
    final_gear = outer_solid.cut(inner_cutter)

    return final_gear


def create_compound_gear(
    module: float,
    outer_teeth: int,
    inner_teeth: int,
    height: float,
    pressureAngle: float = 20.0,
    ratio=0.5,
    outer_angle=0.0,
    inner_angle=0.0,
) -> cq.Workplane:
    """
    Creates a 3D ring gear with both outer and inner teeth.

    Args:
        module (float): Gear module for both sets of teeth.
        outer_teeth (int): Number of teeth on the outside.
        inner_teeth (int): Number of teeth on the inside.
        height (float): The thickness (extrusion height) of the gear.
        pressureAngle (float, optional): Pressure angle in degrees. Defaults to 20.0.

    Returns:
        cq.Workplane: A CadQuery Workplane object containing the final 3D gear.
    """
    # 1. Generate the outer gear profile
    outer_wire = involuteProfile(
        module=module,
        teeth=outer_teeth,
        pressureAngle=pressureAngle,
        internal=False
    )
    outer_pitchRadius, outer_tipRadius, outer_baseRadius, outer_rootRadius = get_radius(
        outer_teeth, module, pressureAngle)

    # 2. Extrude it into a solid 3D object
    outer_ratio = 1.0/outer_tipRadius
    outer_rootRadius *= outer_ratio

    outer_wp = cq.Workplane(obj=outer_wire).toPending()
    outer_solid = outer_wp.extrude(height/outer_ratio).val()
    outer_solid = outer_solid.scale(outer_ratio)
    outer_solid = outer_solid.rotate((0, 0, 0), (0, 0, 1), outer_angle)

    # 3. Generate the inner gear profile
    inner_wire = involuteProfile(
        module=module,
        teeth=inner_teeth,
        pressureAngle=pressureAngle,
        internal=False
    )
    inner_pitchRadius, inner_tipRadius, inner_baseRadius, inner_rootRadius = get_radius(
        inner_teeth, module, pressureAngle)

    # 4. Extrude the inner profile to create a "cutter" object
    inner_ratio = ratio * outer_rootRadius/inner_tipRadius

    inner_tipRadius *= inner_ratio

    inner_wp = cq.Workplane(obj=inner_wire).toPending()
    inner_cutter = inner_wp.extrude(height/inner_ratio).val()
    inner_cutter = inner_cutter.scale(inner_ratio)
    inner_cutter = inner_cutter.rotate((0, 0, 0), (0, 0, 1), inner_angle)

    # 5. Subtract the inner solid from the outer solid
    final_gear = cq.Workplane().add(outer_solid).union(inner_cutter)

    return final_gear
