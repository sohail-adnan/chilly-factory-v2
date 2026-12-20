#!/usr/bin/env bash
# Scaffold a plugin contract-first: spec + failing test + secure
# WPCS boilerplate. Usage: scaffold_plugin.sh <slug> <issue-number>
# Refuses invalid slugs (path traversal) and overwriting anything.
set -euo pipefail
slug="${1:-}"; issue="${2:-}"
[[ "$slug" =~ ^[a-z][a-z0-9-]*[a-z0-9]$|^[a-z]$ ]] || {
  echo "ERROR: slug must be lowercase letters, digits, hyphens" >&2; exit 1; }
[[ "$issue" =~ ^[0-9]+$ ]] || { echo "ERROR: issue must be numeric" >&2; exit 1; }
root="$(pwd)"; tpl="$root/scripts/templates/plugin"
prefix="${slug//-/_}"
title="$(echo "$slug" | sed 's/-/ /g' | awk '{for(i=1;i<=NF;i++)$i=toupper(substr($i,1,1))substr($i,2)}1')"
plugin_dir="$root/wp-content/plugins/$slug"
spec="$root/specs/SPEC-$issue.md"; test="$root/tests/test_$prefix.py"
for p in "$plugin_dir" "$spec" "$test"; do
  [ ! -e "$p" ] || { echo "ERROR: refusing to overwrite $p" >&2; exit 1; }
done
render() { sed -e "s/__SLUG__/$slug/g" -e "s/__PREFIX__/$prefix/g" \
  -e "s/__TITLE__/$title/g" -e "s/__ISSUE__/$issue/g" "$1" > "$2"; }
mkdir -p "$plugin_dir" "$root/specs" "$root/tests"
# 1) Contract spec, 2) failing test (fails until plugin exists),
# 3) secure boilerplate that makes it pass.
render "$tpl/spec.md.tmpl" "$spec"
render "$tpl/test_plugin.py.tmpl" "$test"
render "$tpl/plugin.php.tmpl" "$plugin_dir/$slug.php"
echo "Scaffolded $slug: $spec, $test, $plugin_dir/$slug.php"
echo "Next: tighten the contract clauses, run the test, then local_ci."
