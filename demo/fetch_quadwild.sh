#!/bin/sh
# Clone the upstream commits listed in quadwild-pins.txt.
# The destination is not stored in this repository.
# Usage: sh demo/fetch_quadwild.sh /tmp/quadwild-src
# demo/Dockerfile runs this script during the image build.
set -eu

if [ "$#" -ne 1 ]; then
    echo "usage: sh fetch_quadwild.sh DEST" >&2
    exit 2
fi

dest=$1
script_dir=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
pins=$script_dir/quadwild-pins.txt

if [ ! -f "$pins" ]; then
    echo "missing pin file: $pins" >&2
    exit 1
fi

# Keep the URLs in the pin file. Do not apply a host insteadOf rewrite.
export GIT_CONFIG_GLOBAL=/dev/null
export GIT_CONFIG_SYSTEM=/dev/null
export GIT_TERMINAL_PROMPT=0

pin_clone() {
    url=$1
    sha=$2
    path=$3
    rm -rf "$path"
    mkdir -p "$path"
    git -C "$path" init
    git -C "$path" remote add origin "$url"
    if git -C "$path" fetch --depth 1 origin "$sha"; then
        git -C "$path" checkout --detach FETCH_HEAD
    else
        rm -rf "$path"
        git clone "$url" "$path"
        git -C "$path" checkout --detach "$sha"
    fi
    got=$(git -C "$path" rev-parse HEAD)
    if [ "$got" != "$sha" ]; then
        echo "pin mismatch $path got $got want $sha" >&2
        exit 1
    fi
    echo "pinned $path $sha"
}

mkdir -p "$dest"
while read -r rel url sha extra; do
    case "$rel" in
        ""|\#*) continue ;;
    esac
    if [ -n "${extra:-}" ]; then
        echo "pin line has extra fields: $rel" >&2
        exit 1
    fi
    if [ "$rel" = "." ]; then
        pin_clone "$url" "$sha" "$dest"
    else
        pin_clone "$url" "$sha" "$dest/$rel"
    fi
done < "$pins"
