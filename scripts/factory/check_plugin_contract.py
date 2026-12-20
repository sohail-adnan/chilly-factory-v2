#!/usr/bin/env python3
"""Gate: every plugin PHP needs a matching spec and a matching test.

A plugin is wp-content/plugins/<slug>/ with top-level PHP. Its spec is
any specs/SPEC-*.md naming the slug (or slug with spaces); its test is
any tests/test_*.py naming the slug/prefix, or a plugin tests/*.php.
Fail closed: missing spec or test is an error, never a warning.
"""
import pathlib
import sys


def _read(paths):
    return "\n".join(p.read_text(errors="ignore") for p in paths)


def check_tree(root):
    root = pathlib.Path(root)
    plugins = root / "wp-content" / "plugins"
    if not plugins.is_dir():
        return []
    specs = _read(sorted((root / "specs").glob("SPEC-*.md"))).lower() \
        if (root / "specs").is_dir() else ""
    tests = _read(sorted((root / "tests").glob("test_*.py"))) \
        if (root / "tests").is_dir() else ""
    errors = []
    for plugin in sorted(p for p in plugins.iterdir() if p.is_dir()):
        if not list(plugin.glob("*.php")):
            continue
        slug = plugin.name
        if slug not in specs and slug.replace("-", " ") not in specs:
            errors.append(f"{slug}: plugin PHP without spec "
                          f"(add specs/SPEC-<issue>.md naming {slug})")
        has_php_test = (plugin / "tests").is_dir() and \
            bool(list((plugin / "tests").glob("*.php")))
        if slug not in tests and slug.replace("-", "_") not in tests \
                and not has_php_test:
            errors.append(f"{slug}: plugin PHP without test "
                          f"(add tests/test_{slug.replace('-', '_')}.py)")
    return errors


def main():
    errors = check_tree(pathlib.Path(sys.argv[1] if len(sys.argv) > 1
                                     else "."))
    for e in errors:
        print(f"PLUGIN CONTRACT FAIL: {e}")
    print("PLUGIN CONTRACT: PASS" if not errors
          else f"PLUGIN CONTRACT: FAIL ({len(errors)})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
