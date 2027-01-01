#!/usr/bin/env python3
"""Validate Koine theme sources under themes/ui and themes/document."""
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
AXES = {"ui": "interface", "document": "document"}
MAX_TOTAL = 64 * 1024 * 1024
MAX_FILE = 32 * 1024 * 1024
MAX_ENTRIES = 4096
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")


def fail(message: str) -> None:
    print(f"check-themes: {message}", file=sys.stderr)
    raise SystemExit(1)


def safe_relative(name: str) -> bool:
    if not name or name.startswith("/") or "\\" in name or ":" in name or "\0" in name:
        return False
    parts = name.split("/")
    return all(part not in ("", ".", "..") for part in parts)


def check_theme(axis: str, theme_dir: pathlib.Path) -> None:
    expected_kind = AXES[axis]
    manifest_path = theme_dir / "manifest.toml"
    if not manifest_path.is_file():
        fail(f"{theme_dir}: missing manifest.toml")
    try:
        manifest = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as error:
        fail(f"{manifest_path}: invalid TOML: {error}")

    kind = manifest.get("kind")
    if kind != expected_kind:
        fail(f"{manifest_path}: kind must be {expected_kind!r}, got {kind!r}")
    if manifest.get("schema") != 1:
        fail(f"{manifest_path}: schema must be 1")
    theme_id = manifest.get("id")
    if not isinstance(theme_id, str) or not ID_RE.match(theme_id):
        fail(f"{manifest_path}: invalid id {theme_id!r}")
    if theme_id != theme_dir.name:
        fail(f"{manifest_path}: id {theme_id!r} does not match directory {theme_dir.name!r}")
    for key in ("name", "version", "api", "license"):
        if not isinstance(manifest.get(key), str) or not manifest[key].strip():
            fail(f"{manifest_path}: missing {key}")
    if not re.match(r"^\d+\.\d+\.\d+([-+].*)?$", manifest["version"]):
        fail(f"{manifest_path}: invalid version {manifest['version']!r}")

    section = manifest.get(kind)
    if not isinstance(section, dict):
        fail(f"{manifest_path}: missing [{kind}] section")
    entry = section.get("entry")
    if not isinstance(entry, str) or not safe_relative(entry):
        fail(f"{manifest_path}: invalid entry path {entry!r}")
    entry_path = theme_dir / entry
    if not entry_path.is_file():
        fail(f"{manifest_path}: entry file not found: {entry}")

    files = []
    total = 0
    for path in sorted(theme_dir.rglob("*")):
        if path.is_symlink():
            fail(f"{path}: symlinks are not allowed")
        if not path.is_file():
            continue
        size = path.stat().st_size
        if size > MAX_FILE:
            fail(f"{path}: file is too large")
        total += size
        files.append(path)
    if len(files) > MAX_ENTRIES:
        fail(f"{theme_dir}: too many files")
    if total > MAX_TOTAL:
        fail(f"{theme_dir}: package exceeds total size limit")

    if entry_path.suffix.lower() == ".css":
        css = entry_path.read_text(encoding="utf-8")
        if css.count("{") != css.count("}"):
            fail(f"{entry_path}: unbalanced braces")
        if re.search(r"@import\b", css, re.IGNORECASE):
            fail(f"{entry_path}: @import is not allowed")
        for match in re.finditer(r"url\(\s*['\"]?([^'\")]+)", css, re.IGNORECASE):
            raw = match.group(1).strip()
            lower = raw.lower()
            if lower.startswith(("http:", "https:", "//")):
                fail(f"{entry_path}: remote url() is not allowed: {raw}")
            if lower.startswith(("data:", "#")):
                continue
            cleaned = raw.split("?", 1)[0].split("#", 1)[0]
            target = (entry_path.parent / cleaned).resolve()
            try:
                target.relative_to(theme_dir.resolve())
            except ValueError:
                fail(f"{entry_path}: asset escapes theme directory: {raw}")
            if not target.is_file():
                fail(f"{entry_path}: referenced asset not found: {raw}")


def main() -> int:
    count = 0
    for axis in AXES:
        base = ROOT / "themes" / axis
        if not base.is_dir():
            continue
        for theme_dir in sorted(path for path in base.iterdir() if path.is_dir()):
            if theme_dir.name.startswith("."):
                continue
            check_theme(axis, theme_dir)
            count += 1
    print(f"check-themes: ok ({count} theme(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
