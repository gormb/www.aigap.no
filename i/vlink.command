#!/bin/bash
cd "$(dirname "$0")" || exit 1
python3 vlink.py status "../i/v*.*"
read -r -p "Press Enter to run move files from download directory... " _
python3 vlink_dl_get.py "../i/" "/v*.*"
read -r -p "Press Enter to run update... " _
python3 vlink.py update "../i/v*.*"
