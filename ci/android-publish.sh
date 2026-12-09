# Publish one CI step's log and status to the ci-failure-logs branch (best effort).
# No shebang on purpose: invoked as "bash ci/android-publish.sh", so the executable-bit
# rule of the check suite does not apply.
set -u
name=${1:?step name}
status=${2:-unknown}
mkdir -p ci-logs-check
if [ -f "android-$name.log" ]; then
  cp "android-$name.log" "ci-logs-check/android-$name.run-${GITHUB_RUN_ID:-local}.log"
fi
echo "step $name status=$status commit=$(git rev-parse --short HEAD 2>/dev/null || echo '?')" \
  > "ci-logs-check/android-$name.status"
git config user.name "Louis leneveu"
git config user.email "louisleneveu@users.noreply.github.com"
git add ci-logs-check
git commit -m "ci: android $name step status=$status (run ${GITHUB_RUN_ID:-local})" || exit 0
git push -f origin HEAD:ci-failure-logs || exit 0
