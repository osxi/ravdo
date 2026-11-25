#!/bin/sh
# Install ravdo into a project from this checkout:
#   ./install.sh [dir] [ravdo init options]      e.g.  ./install.sh my-project --yes
# Checks Python 3.11+ and git, then runs `framework/ravdo init` with your arguments. It installs
# no tools; a missing one is reported and nothing is written. Set PYTHON to pick an interpreter.
set -eu

# Follow symlinks (a link to this script, or a link to a link) to the real file, so the checkout
# is found from a symlinked invocation. Plain POSIX sh: readlink without -f, which macOS lacks.
script=$0
hops=0
while [ -L "$script" ]; do
  hops=$((hops + 1))
  [ "$hops" -le 40 ] || {
    echo "install.sh: too many symlinks while resolving $0" >&2
    exit 1
  }
  target=$(readlink "$script") || break
  case $target in
    /*) script=$target ;;
    *) case $script in
         */*) script=${script%/*}/$target ;;
         *) script=$target ;;
       esac ;;
  esac
done

case $script in
  */*) here=${script%/*} ;;
  *) here=. ;;
esac
here=$(CDPATH= cd -- "$here" && pwd)
[ -f "$here/framework/ravdo" ] || {
  echo "install.sh: cannot find framework/ravdo next to this script; run it from a ravdo checkout" >&2
  exit 1
}

problems=
old=
py=
if [ -n "${PYTHON:-}" ]; then
  candidates=$PYTHON
else
  candidates="python3 python3.14 python3.13 python3.12 python3.11"
fi
for candidate in $candidates; do
  command -v "$candidate" >/dev/null 2>&1 || continue
  if "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 11))' >/dev/null 2>&1; then
    py=$candidate
    break
  fi
  if [ -z "$old" ]; then
    found=$("$candidate" -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null) || found=unknown
    old="$candidate is $found"
  fi
done
if [ -z "$py" ]; then
  if [ -n "$old" ]; then
    problems="Python 3.11+ is required, but $old (with asdf or mise, run: asdf install)"
  elif [ -n "${PYTHON:-}" ]; then
    problems="Python 3.11+ is required, but PYTHON=$PYTHON was not found"
  else
    problems="Python 3.11+ is required, but no python3 was found on PATH"
  fi
fi
if ! command -v git >/dev/null 2>&1; then
  problems="${problems:+$problems
}git is required, but it was not found on PATH"
fi
if [ -n "$problems" ]; then
  printf 'install.sh: %s\n' "$problems" >&2
  exit 1
fi

exec "$py" "$here/framework/ravdo" init "$@"
