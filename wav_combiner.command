#!/bin/zsh
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
VENV_PYTHON="$VENV_DIR/bin/python3"
APP_SCRIPT="$SCRIPT_DIR/wav_combiner.py"

find_python_with_tk() {
  local candidates=()
  local py

  # 1. Official python.org macOS installer (includes Tcl/Tk out of the box)
  if [[ -x "/Library/Frameworks/Python.framework/Versions/Current/bin/python3" ]]; then
    candidates+=("/Library/Frameworks/Python.framework/Versions/Current/bin/python3")
  fi
  for py in /Library/Frameworks/Python.framework/Versions/*/bin/python3(N); do
    candidates+=("$py")
  done

  # 2. Python in PATH (e.g. Homebrew with python-tk installed)
  for py in ${(f)"$(which -a python3 2>/dev/null || true)"}; do
    candidates+=("$py")
  done
  for py in /opt/homebrew/bin/python3*(N) /usr/local/bin/python3*(N); do
    [[ -x "$py" ]] && candidates+=("$py")
  done

  # 3. Common Conda / Miniforge / Mambaforge base locations (if present)
  for py in \
    "$HOME/miniforge3/bin/python3" \
    "$HOME/mambaforge/bin/python3" \
    "$HOME/miniconda3/bin/python3" \
    "$HOME/anaconda3/bin/python3" \
    "/opt/homebrew/Caskroom/miniforge/base/bin/python3"; do
    [[ -x "$py" ]] && candidates+=("$py")
  done

  for py in "${candidates[@]}"; do
    # Skip Apple's /usr/bin/python3 stub if Command Line Tools aren't configured
    [[ "$py" == "/usr/bin/python3" ]] && continue
    if "$py" -c "import tkinter, venv" >/dev/null 2>&1; then
      echo "$py"
      return 0
    fi
  done

  return 1
}

if [[ ! -x "$VENV_PYTHON" ]] || ! "$VENV_PYTHON" -c "import tkinter, tkinterdnd2" >/dev/null 2>&1; then
  echo "Setting up WAV Combiner environment (first-time setup)..."

  BASE_PYTHON="$(find_python_with_tk || true)"
  if [[ -z "$BASE_PYTHON" ]]; then
    MSG="Python 3 with Tkinter was not found on this Mac.\n\nPlease install the official macOS Python from:\nhttps://www.python.org/downloads/macos/\n\nThen double-click wav_combiner.command again."
    echo ""
    echo "$MSG"
    osascript -e "display dialog \"Python 3 with Tkinter was not found on this Mac.\n\nPlease download and install Python for macOS from:\nhttps://www.python.org/downloads/macos/\n\nThen run WAV Combiner again.\" buttons {\"OK\"} default button \"OK\" with title \"WAV Combiner Setup\"" >/dev/null 2>&1 || true
    exit 1
  fi

  echo "Using Python: $BASE_PYTHON"
  if [[ ! -d "$VENV_DIR" ]]; then
    echo "Creating virtual environment in .venv ..."
    "$BASE_PYTHON" -m venv "$VENV_DIR"
  fi

  echo "Installing tkinterdnd2..."
  "$VENV_PYTHON" -m pip install --upgrade pip >/dev/null
  "$VENV_PYTHON" -m pip install tkinterdnd2
  echo "Setup complete."
fi

exec "$VENV_PYTHON" "$APP_SCRIPT" "$@"
