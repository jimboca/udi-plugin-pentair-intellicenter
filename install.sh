#!/usr/bin/env bash
set -euo pipefail

PIP_FLAGS=(--user --upgrade --no-warn-script-location --no-input)

pip3 install "${PIP_FLAGS[@]}" udi_interface markdown2 'websockets>=15.0' 'zeroconf>=0.136.2'

# pyintellicenter 0.5.1 advertises Requires-Python >=3.13 to match Home
# Assistant. The wheel is pure Python and imports on eisy 3.12.14.
pip3 install "${PIP_FLAGS[@]}" --ignore-requires-python 'pyintellicenter==0.5.1'

if ! python3 -c 'import pyintellicenter' >/dev/null 2>&1; then
  echo "ERROR: pyintellicenter did not import after install" >&2
  exit 1
fi
