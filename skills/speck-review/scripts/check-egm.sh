#!/usr/bin/env bash
# Check that the Elephant-Goldfish Model (EGM) plugin is installed and enabled
# in Claude Code. speck-review needs it for its fresh-context reviewers
# (ADR-0008); no other speck skill does.
#
# EXIT CODES
#   0  egm@egm is installed and enabled
#   1  it is missing or disabled; how to install it is printed on stderr
#   2  the `claude` command is not available, so this cannot be checked
set -euo pipefail

install_help() {
    cat >&2 <<'HELP'
speck-review needs the Elephant-Goldfish Model (EGM) plugin. Install it, then
start a new Claude Code session:

    claude plugin marketplace add google/elephant-goldfish-model
    claude plugin install egm@egm

Source: https://github.com/google/elephant-goldfish-model
HELP
}

if ! command -v claude >/dev/null 2>&1; then
    echo "cannot check for EGM: the claude command is not on PATH" >&2
    install_help
    exit 2
fi

plugins_json="$(claude plugin list --json 2>/dev/null || true)"

# WHY jq when present: the JSON is the stable interface; the grep fallback only
# looks for the id, so it cannot tell a disabled plugin from an enabled one.
if command -v jq >/dev/null 2>&1; then
    enabled="$(jq -r '[.[] | select(.id | startswith("egm@")) | .enabled] | any' <<<"$plugins_json" 2>/dev/null || echo false)"
else
    enabled=false
    grep -q '"id": *"egm@' <<<"$plugins_json" && enabled=true
fi

if [[ $enabled == true ]]; then
    echo "egm: installed and enabled"
    exit 0
fi

install_help
exit 1
