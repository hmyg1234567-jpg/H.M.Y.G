#!/bin/bash
# Boot Forge 1.16.5 dedicated server with mods from $RUNDIR/mods, wait for Done, issue commands, stop.
# Usage: run_server_qa.sh <autocmd-file or ->  (env: JAVA_BIN, RUNDIR, BOOT_TIMEOUT)
set -u
JAVA_BIN="${JAVA_BIN:-/usr/local/lib/python3.11/dist-packages/jdk4py/java-runtime/bin/java}"
RUNDIR="${RUNDIR:-/tmp/forge/run46}"
BOOT_TIMEOUT="${BOOT_TIMEOUT:-240}"
cd "$RUNDIR" || exit 2
rm -rf logs world_qa crash-reports
CMDS_FILE="${1:--}"
OPENS="${OPENS_OVERRIDE---add-opens java.base/java.lang=ALL-UNNAMED --add-opens java.base/java.lang.invoke=ALL-UNNAMED --add-opens java.base/java.lang.reflect=ALL-UNNAMED --add-opens java.base/java.util=ALL-UNNAMED --add-opens java.base/java.util.jar=ALL-UNNAMED --add-opens java.base/java.net=ALL-UNNAMED --add-opens java.base/java.nio=ALL-UNNAMED --add-opens java.base/sun.nio.ch=ALL-UNNAMED --add-opens java.base/java.io=ALL-UNNAMED --add-opens java.base/sun.util.calendar=ALL-UNNAMED --add-opens java.base/sun.security.util=ALL-UNNAMED --add-exports java.base/sun.security.util=ALL-UNNAMED --add-opens java.base/jdk.internal.loader=ALL-UNNAMED --add-opens java.desktop/java.awt.font=ALL-UNNAMED --add-opens java.base/sun.misc=ALL-UNNAMED}"
(
  deadline=$(( $(date +%s) + BOOT_TIMEOUT ))
  while [ "$(date +%s)" -lt "$deadline" ]; do
    sleep 2
    if grep -q 'Done (' logs/latest.log 2>/dev/null; then break; fi
    if grep -qE 'Exception in thread|FATAL' boot_stdout.txt 2>/dev/null; then break; fi
  done
  if [ -f "$CMDS_FILE" ]; then cat "$CMDS_FILE"; fi
  echo "say HMYG_QA_SERVER_BOOTED"
  sleep 3
  echo "stop"
  sleep 5
) | timeout $((BOOT_TIMEOUT + 60)) "$JAVA_BIN" $OPENS -Xmx1536M -jar forge-1.16.5-36.2.22.jar nogui > boot_stdout.txt 2>&1
echo "JAVA_EXIT:$?"
grep -E "Done \(|HMYG_QA_SERVER_BOOTED" logs/latest.log boot_stdout.txt 2>/dev/null | head -n 10
