#!/bin/sh
# POSIX-compliant launcher for visualizing the best genome

python3 -m venv venv
. venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python visualize_winner.py
