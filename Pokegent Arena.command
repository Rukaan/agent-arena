#!/bin/zsh
# Double-click to start Pokegent Arena and open it in your browser.
# Close this window to stop the dashboard. Your agents keep running either way.
source ~/.zshrc >/dev/null 2>&1
cd "$(dirname "$0")" || exit 1
# Use the friendly name when /etc/hosts maps it, otherwise the plain local address.
if grep -qE "^[^#]*[[:space:]]pokegent\.arena([[:space:]]|$)" /etc/hosts 2>/dev/null; then URL=http://pokegent.arena:4747; else URL=http://127.0.0.1:4747; fi
if curl -s -o /dev/null http://127.0.0.1:4747/ ; then
  echo "Pokegent Arena is already running."
else
  (sleep 1; open "$URL") &
  exec node server.js
fi
open "$URL"
