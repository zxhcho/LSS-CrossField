#!/bin/sh
# Binaries in this image. Data and weights come only from arguments.
set -eu

export SINGLEARN_BIN_MORSE=/usr/local/bin/morse_min_extraction
export SINGLEARN_BIN_TC=/usr/local/bin/index_prescription
export SINGLEARN_BIN_ALIGN=/usr/local/bin/cross_align_to_boundary
export SINGLEARN_BIN_QUADWILD=/usr/local/bin/quadwild

has_evaluate=0
has_weights=0
for arg in "$@"; do
    case "$arg" in
        --evaluate|--evaluate=*)
            has_evaluate=1
            ;;
        --weights|--weights=*)
            has_weights=1
            ;;
    esac
done

if [ "$has_evaluate" -ne 1 ] || [ "$has_weights" -ne 1 ]; then
    echo "--evaluate and --weights are required" >&2
    exit 2
fi

exec python3 /opt/lss/demo/run_gear_demo.py "$@"
