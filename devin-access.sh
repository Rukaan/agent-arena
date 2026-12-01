#!/bin/bash
# devin-access.sh: let the Devin CLI work in your code folder.
#
#   bash devin-access.sh            trust the "code" folder (recommended: uses Devin's own trust prompt)
#   bash devin-access.sh check      show which folders Devin currently trusts
#   bash devin-access.sh everything turn Devin's trust check OFF for every folder on this laptop (broad, asks first)
#   bash devin-access.sh undo       put the trust check back
#
# Nothing here reads your Devin sign-in. The only file it ever edits is ~/.config/devin/config.json,
# and only for "everything" / "undo" (a backup is kept next to it).

CODE="$HOME/Documents/code"
CFG="$HOME/.config/devin/config.json"
BAK="$CFG.pokegent-backup"

command -v devin >/dev/null 2>&1 || { echo "The devin command was not found. Install it first."; exit 1; }

# Runs a harmless one-word prompt. An untrusted folder is refused straight away (nothing is sent).
probe() {
  local out
  out=$(cd "$1" && devin -p "Reply with exactly one word: READY. Do not read or change any files." --permission-mode auto 2>&1 | head -3)
  if echo "$out" | grep -qi "untrusted workspace"; then echo "NOT trusted"; else echo "trusted  (Devin answered)"; fi
}

check() {
  echo "Checking folders (a trusted folder costs one tiny Devin request each)..."
  printf "  %-34s %s\n" "code (the main folder)" "$(probe "$CODE")"
  for d in $(ls -d "$CODE"/*/ 2>/dev/null | head -4); do
    printf "  %-34s %s\n" "$(basename "$d")" "$(probe "$d")"
  done
}

case "${1:-trust}" in
  trust)
    echo "Devin will ask whether you trust $CODE."
    echo "Accept it, then press Ctrl+C to leave Devin. The script then checks the result."
    read -r -p "Press Enter to open Devin in that folder... " _
    (cd "$CODE" && devin)
    echo
    check
    echo
    echo "If sub-folders show NOT trusted, trust is per folder: run 'cd <folder> && devin' once in each,"
    echo "or use:  bash $0 everything"
    ;;
  check)
    check
    ;;
  everything)
    echo "This turns OFF Devin's workspace-trust check for EVERY folder on this laptop, not just 'code'."
    echo "Devin could then run in any folder without asking, including ones you have never looked at."
    read -r -p "Type yes to continue: " ans
    [ "$ans" = "yes" ] || { echo "Cancelled. Nothing changed."; exit 0; }
    mkdir -p "$(dirname "$CFG")"
    [ -f "$CFG" ] && cp "$CFG" "$BAK" && echo "Backup saved: $BAK"
    python3 - "$CFG" <<'PY'
import json, os, sys
p = sys.argv[1]
d = json.load(open(p)) if os.path.exists(p) else {}
d["respect_workspace_trust"] = False
json.dump(d, open(p, "w"), indent=2)
PY
    chmod 600 "$CFG"
    echo "Done. Devin no longer checks workspace trust. Undo any time with:  bash $0 undo"
    ;;
  undo)
    if [ -f "$BAK" ]; then
      cp "$BAK" "$CFG" && echo "Restored your previous Devin config."
    elif [ -f "$CFG" ]; then
      python3 - "$CFG" <<'PY'
import json, sys
p = sys.argv[1]
d = json.load(open(p)); d.pop("respect_workspace_trust", None)
json.dump(d, open(p, "w"), indent=2)
PY
      echo "Removed the trust override from your Devin config."
    else
      echo "Nothing to undo."
    fi
    ;;
  *)
    echo "Unknown option: $1"; sed -n 2,8p "$0"; exit 1;;
esac
