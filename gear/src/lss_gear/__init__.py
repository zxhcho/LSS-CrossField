"""Compound-gear geometry and singularity rules A and B."""

from lss_gear.compound import create_compound_gear, create_ring_gear
from lss_gear.gear_sing import (
    gear_singularity_pattern_ring_6,
    gear_singularity_pattern_ring_7,
)

__all__ = [
    "create_compound_gear",
    "create_ring_gear",
    "gear_singularity_pattern_ring_6",
    "gear_singularity_pattern_ring_7",
]
