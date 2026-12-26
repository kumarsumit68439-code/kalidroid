#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

if ! command -v pkg >/dev/null 2>&1; then
  echo 'Open this project from Termux and run this script there.' >&2
  exit 1
fi

project_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
install_dir="$HOME/.local/bin"
mkdir -p "$install_dir"
install -m 0755 "$project_dir/kalidroid" "$install_dir/kalidroid"

case ":$PATH:" in
  *":$install_dir:"*) ;;
  *)
    profile="$HOME/.bashrc"
    touch "$profile"
    if ! grep -Fq 'export PATH="$HOME/.local/bin:$PATH"' "$profile"; then
      printf '\nexport PATH="$HOME/.local/bin:$PATH"\n' >> "$profile"
    fi
    ;;
esac

echo 'Launcher installed at ~/.local/bin/kalidroid'
echo 'Open a new Termux session, then run: kalidroid setup'
