#!/usr/bin/env bash
# Closed-surface Poincaré–Hopf gate: illegal index set MUST NOT write a cross field.
set -u
BIN="${1:?index_prescription binary}"
FIXTURE="${2:?fixtures dir}"
TMPDIR="$(mktemp -d)"
OUT="${TMPDIR}/cross.vtk"
set +e
"${BIN}" \
  --mesh="${FIXTURE}/tetrahedron.obj" \
  --sing="${FIXTURE}/tetrahedron_illegal.vtk" \
  --cross="${OUT}"
code=$?
set -e
if [[ "${code}" -eq 0 ]]; then
  echo "PH gate: expected nonzero exit, got 0" >&2
  rm -rf "${TMPDIR}"
  exit 1
fi
if [[ -e "${OUT}" ]]; then
  echo "PH gate: cross-field file was written: ${OUT}" >&2
  rm -rf "${TMPDIR}"
  exit 1
fi
echo "PH gate: exit=${code}, no cross-field file"
rm -rf "${TMPDIR}"
exit 0
