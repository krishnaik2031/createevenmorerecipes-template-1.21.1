#!/usr/bin/env bash
# SessionStart hook: prepare a Claude Code cloud VM (guide/cloud.md). Does nothing on a local machine.
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
root=$(cd "$(dirname "$0")/.." && pwd)
prop() { sed -n "s/^$1 *= *//p" "$root/gradle.properties" | tr -d '\r'; }

# Pillow: the generators draw textures and check_all reruns them; same version as the Mac so PNGs match.
python3 -c 'import PIL, sys; sys.exit(PIL.__version__ != "11.3.0")' 2>/dev/null \
  || pip install -q pillow==11.3.0 >/dev/null 2>&1 || echo "cloud_setup: could not install pillow==11.3.0"

# Create's sources jar for tools/create_src.py (the build alone does not download it).
ver=$(prop create_version); mc=$(prop minecraft_version); name="create-$mc-$ver-sources.jar"
dir="$HOME/.gradle/caches/modules-2/files-2.1/com.simibubi.create/create-$mc/$ver/manual"
if [ ! -f "$dir/$name" ]; then
  mkdir -p "$dir" && curl -sfL -o "$dir/$name.part" "https://maven.createmod.net/com/simibubi/create/create-$mc/$ver/$name" \
    && mv "$dir/$name.part" "$dir/$name" || echo "cloud_setup: could not download $name (is maven.createmod.net allowed?)"
fi
echo "Cloud session: follow guide/cloud.md (session branch + PR, no worktree, no push to main)."
