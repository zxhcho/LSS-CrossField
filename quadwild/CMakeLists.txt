cmake_minimum_required(VERSION 3.16)
project(lss_quadwild LANGUAGES NONE)

# Quad extraction is QuadWild, called by cross_to_quad.py.
# This project does not fetch or compile QuadWild.
message(STATUS
  "Quad entry: python3 ${CMAKE_CURRENT_LIST_DIR}/cross_to_quad.py. "
  "It calls the QuadWild executable in SINGLEARN_BIN_QUADWILD. "
  "QuadWild is not fetched or compiled here.")
install(PROGRAMS ${CMAKE_CURRENT_LIST_DIR}/cross_to_quad.py DESTINATION bin)
