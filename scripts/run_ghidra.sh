#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export JAVA_HOME='/Applications/Android Studio.app/Contents/jbr/Contents/Home'
export XDG_CONFIG_HOME="$PWD/work/ghidra-settings"
export XDG_CACHE_HOME="$PWD/work/ghidra-settings"
work/tools/ghidra_12.1.4_PUBLIC/support/analyzeHeadless work/ghidra-project Marbles -process marbles.mmb -scriptPath "$PWD/scripts" -preScript RecoverThunks.java -postScript ExportAnalysis.java "$PWD/analysis/ghidra" -analysisTimeoutPerFile 300 -log "$PWD/analysis/ghidra-export.log"
