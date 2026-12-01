#!/bin/bash
# k.sh: svm.sh k senza il rumore di xdotool
cd "$(dirname "$0")"
./svm.sh k "$@" 2>&1 | grep -v -e XGetInputFocus -e 'X Error' -e 'Major opcode' -e 'Resource id' -e 'Serial number' -e 'Current serial' -e 'Failed request'
exit 0
