#!/usr/bin/env bash
# Step-5 leak-check demo for freefall PR #2118.
# Runs the exact grep patterns from main and from the PR head of
# clients/linux/packaging/build-appimage.sh against sample shipped files,
# with HOME=/root (the root-build case from #2114).
set -u
cd "$(dirname "$0")"
mkdir -p sample/usr/bin sample/site-packages/freefall
printf 'atspi path: /org/a11y/atspi/accessible/root\n' > sample/usr/bin/freefall-linux
printf 'clean module, no build paths\n' > sample/site-packages/freefall/__init__.py
printf 'leaked: /root/.cargo/registry/src/index.crates.io-abc\n' > sample/site-packages/freefall/leaked.py
printf 'checkout: /home/builder/freefall/clients\n' > sample/site-packages/freefall/checkout.py

export HOME=/root
ROOT=/home/builder/freefall
OURS=(sample/usr sample/site-packages/freefall)

echo "HOME=$HOME  ROOT=$ROOT"
echo
echo "== sample files =="
grep -r . "${OURS[@]}"
echo
echo "== BEFORE (main): grep -rlF -e \"\$HOME\" -e \"\$ROOT\" =="
LEAKS=$(grep -rlF --binary-files=text -e "$HOME" -e "$ROOT" "${OURS[@]}" || true)
echo "$LEAKS"
echo "-> step 5 would FAIL the build (false positive: AT-SPI .../root)"
echo
echo "== AFTER (PR #2118): grep -rlF -e \"\${HOME%/}/\" -e \"\$ROOT\" =="
LEAKS=$(grep -rlF --binary-files=text -e "${HOME%/}/" -e "$ROOT" "${OURS[@]}" || true)
echo "$LEAKS"
echo "-> real leaks still caught (/root/.cargo/... and bare \$ROOT),"
echo "   AT-SPI false positive gone"
