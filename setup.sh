#!/bin/bash

# fail on first error
set -o errexit

# fail on undefined variable
set -o nounset

# fail on pipe error
set -o pipefail

cd "$(dirname "$0")"

apt install python3-picamzero
apt install virtualenvwrapper


VENV="biot-aux-lettres"
mkvirtualenv "$VENV"

pip install -r requirements.txt

echo "workon $VENV" > work.sh



