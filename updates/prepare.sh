#!/usr/bin/env bash
# Prepare a clean, cumulative source tree without modifying the original archives.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
version=${1:-4.1.4}
out=${2:?Specify an empty output directory}
case "$version" in 2.5.2|2.6.0|2.7.0|3.0.0|3.0.1|3.1.0|4.0.0|4.1.0|4.1.1|4.1.2|4.1.3|4.1.4) ;; *) echo "Unknown target" >&2; exit 1;; esac
mkdir -p "$out"
cd "$out"
[[ -z "$(ls -A)" ]] || { echo "Output directory must be empty" >&2; exit 1; }
cat "$root"/Melune-source.part{1,2} > Melune.zip
unzip -q Melune.zip
cd Melune-main
# Isolate patch paths even when preparing inside another checkout.
git init -q
for stage in 2.5.2 2.6.0 2.7.0 3.0.0 3.0.1 3.1.0 4.0.0 4.1.0 4.1.1 4.1.2 4.1.3 4.1.4; do
    git apply --whitespace=error "$root/updates/$stage.patch"
    if [[ "$stage" == 4.1.4 ]]; then git apply --whitespace=error "$root/updates/mobile414.patch"; fi
    grep -Fq "versionName = \"$stage\"" app/build.gradle.kts
    [[ "$stage" != "$version" ]] || break
done
rm -rf .git
cd ..
zip -qr Melune.zip Melune-main
unzip -tq Melune.zip

