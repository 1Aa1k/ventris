#!/usr/bin/env bash
# Run the upstream CI checks without Docker: compile every ksy with
# kaitai-struct-compiler 0.10 (as .gitlab-ci.yml does), then the tox lint
# envs and pytest. KSC must point at a ksc 0.10 binary. The virtualenv lives
# outside the tree because setup.cfg's flake8 exclude list replaces the
# defaults and would lint it.
set -euo pipefail

KSC=${KSC:?set KSC to the kaitai-struct-compiler 0.10 binary}
VENV=${VENV:-$HOME/.venvs/satdecode}
ENVS=${ENVS:-yamllint,flake8,isort,yapf,pylint}

cd "$(dirname "$0")/../.."
find satnogsdecoders/decoder -name '*.py' ! -name '__init__.py' -delete
"$KSC" --target python --outdir satnogsdecoders/decoder ksy/*.ksy
echo "compiled: $(ls satnogsdecoders/decoder/*.py | grep -vc __init__) of $(ls ksy/*.ksy | wc -l) ksy"

[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
"$VENV/bin/pip" -q install -c constraints.txt tox pytest
"$VENV/bin/pip" -q install -e .

status=0
"$VENV/bin/tox" -e "$ENVS" || status=$?
"$VENV/bin/pytest" -q tests || status=$?
exit $status
