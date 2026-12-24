#!/bin/sh
# Agent Skills Sync installer — no sudo, no network, stdlib-only Python.
# Installs `agent-skills-sync` plus the legacy `skill-sync` alias.
# Usage: ./install.sh [--prefix DIR] [--uninstall]
set -eu

PREFIX="${AGENT_SKILLS_SYNC_PREFIX:-${SKILL_SYNC_PREFIX:-}}"
ACTION="install"
while [ $# -gt 0 ]; do
  case "$1" in
    --prefix)
      [ $# -ge 2 ] || { echo "error: --prefix needs a directory" >&2; exit 2; }
      PREFIX="$2"; shift 2 ;;
    --prefix=*) PREFIX="${1#--prefix=}"; shift ;;
    --uninstall) ACTION="uninstall"; shift ;;
    -h|--help) echo "usage: ./install.sh [--prefix DIR] [--uninstall]"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
if [ -z "$PREFIX" ]; then
  if [ -n "${HOME:-}" ]; then
    PREFIX="$HOME/.local"
  else
    echo "error: HOME is not set; pass --prefix DIR" >&2; exit 2
  fi
fi
case "$PREFIX" in
  /*) ;;
  *) PREFIX="$(pwd)/$PREFIX" ;;
esac

# Resolve $0 through symlinks so a linked installer finds its sources.
SELF="$0"
while [ -L "$SELF" ]; do
  LINK="$(readlink "$SELF")"
  case "$LINK" in
    /*) SELF="$LINK" ;;
    *) SELF="$(dirname "$SELF")/$LINK" ;;
  esac
done
SRC_DIR="$(cd "$(dirname "$SELF")" && pwd)"
BIN_DIR="$PREFIX/bin"
DEST="$BIN_DIR/agent-skills-sync"
ALIAS="$BIN_DIR/skill-sync"

# Ours only if: a symlink whose target basename is exactly one of our
# command names and (target missing, or its head carries our marker);
# or a regular file whose head carries our marker. A user file that
# merely mentions skill-sync is never overwritten or removed.
has_marker() {
  head -n 5 "$1" 2>/dev/null | grep -qE \
    'Agent Skills Sync:|Legacy alias: skill-sync|"""skill-sync:'
}
is_ours() {
  if [ -L "$1" ]; then
    TARGET="$(readlink "$1")"
    case "$(basename "$TARGET")" in
      agent-skills-sync|skill-sync) ;;
      *) return 1 ;;
    esac
    case "$TARGET" in
      /*) RESOLVED="$TARGET" ;;
      *) RESOLVED="$(dirname "$1")/$TARGET" ;;
    esac
    [ ! -e "$RESOLVED" ] && return 0
    has_marker "$RESOLVED"
    return
  fi
  [ -f "$1" ] && has_marker "$1"
}

# Preflight both destinations before changing anything: no half-install
# or half-uninstall when one side is a foreign file.
check_dest() {
  if { [ -e "$1" ] || [ -L "$1" ]; } && ! is_ours "$1"; then
    echo "error: $1 exists and is not Agent Skills Sync; refusing to touch it" >&2
    exit 1
  fi
}

remove_one() {
  if [ -e "$1" ] || [ -L "$1" ]; then
    rm -f "$1"; echo "removed $1"
  else
    echo "nothing installed at $1"
  fi
}

install_one() {  # $1 = source file, $2 = destination (preflighted)
  # A previous copy (not symlink) may carry local edits: back it up.
  if [ -f "$2" ] && [ ! -L "$2" ]; then
    BACKUP="$2.bak-$(date +%Y%m%d%H%M%S)"
    mv "$2" "$BACKUP"
    echo "backed up previous copy to $BACKUP"
  fi
  # Symlink so `git pull` in this checkout updates the installed CLI.
  # Fall back to a copy where symlinks are unavailable. (The copied
  # skill-sync alias forwards to agent-skills-sync beside it.)
  # Never cp onto a symlink: remove it first so the copy cannot write
  # through to the link target.
  rm -f "$2"
  if ln -s "$1" "$2" 2>/dev/null; then
    echo "linked $2 -> $1"
  else
    cp "$1" "$2"
    chmod +x "$2" 2>/dev/null || true
    echo "copied to $2 (symlink unavailable)"
  fi
}

check_dest "$DEST"
check_dest "$ALIAS"

if [ "$ACTION" = "uninstall" ]; then
  remove_one "$DEST"
  remove_one "$ALIAS"
  exit 0
fi

command -v python3 >/dev/null 2>&1 || {
  echo "error: python3 not found (Agent Skills Sync needs Python 3.9+)" >&2; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' || {
  echo "error: Python 3.9+ required, found $(python3 --version)" >&2; exit 1; }
for src in bin/agent-skills-sync bin/skill-sync; do
  [ -f "$SRC_DIR/$src" ] || {
    echo "error: $src not found next to install.sh" >&2; exit 1; }
done

chmod +x "$SRC_DIR/bin/agent-skills-sync" "$SRC_DIR/bin/skill-sync" 2>/dev/null || true
mkdir -p "$BIN_DIR"
install_one "$SRC_DIR/bin/agent-skills-sync" "$DEST"
install_one "$SRC_DIR/bin/skill-sync" "$ALIAS"

"$DEST" --version
"$ALIAS" --version >/dev/null
case ":$PATH:" in
  *":$BIN_DIR:"*) echo "ready: agent-skills-sync doctor" ;;
  *) echo "note: $BIN_DIR is not on PATH; add:"
     echo "  export PATH=\"$BIN_DIR:\$PATH\"" ;;
esac
