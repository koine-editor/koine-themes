# Koine Theme Package (.kns) Specification

Status: draft. This document describes the planned visual theme package format
for Koine. Koine uses the same `.kns` container for interface themes, editor
themes and language packages; this document covers the `[ui]` and `[editor]`
sections.

## Two independent axes

| Axis | Settings import location | Installed directory | Root attribute | Scope |
|---|---|---|---|---|
| Interface theme | Settings -> Appearance -> Interface style | `themes/ui/<id>/` | `data-ui-style="<id>"` | Application shell only |
| Editor theme | Settings -> Editor -> Editor theme | `themes/editor/<id>/` | `data-editor-style="<id>"` | Source editor only |

Selecting an interface theme does not change the editor theme and vice versa.
Each axis stores its own selected id. A package may contain both sections; each
import location installs and manages the section matching that axis.

## Container

`.kns` is a ZIP archive with paths using `/`. Unsafe paths (absolute paths,
`..`, `.`, empty segments, backslashes, colons, NUL) are rejected. Limits:

| Item | Limit |
|---|---|
| Total extracted size | 64 MiB |
| Single file | 32 MiB |
| Entries | 4096 |
| Path length | 512 bytes |

Recommended layout:

```text
manifest.toml
icon.svg
theme.css
assets/
fonts/
LICENSE.md
```

## Manifest

```toml
schema = 1
id = "plain"
name = "Plain"
version = "0.1.0"
api = "v1.0"
description = "A quiet, print-like interface style."
authors = ["Koine"]
license = "BSD-2-Clause"
icon = "icon.svg"

[ui]
entry = "theme.css"

# or, for an editor theme:
# [editor]
# entry = "theme.css"

[update]
manifest = "https://raw.githubusercontent.com/koine-editor/koine-themes/main/latest.json"
```

- `id`: lowercase letters, digits, `.`, `_`, `-`; 1-64 characters.
- `api`: host API version; `v1.0` for the current host.
- `icon`: optional relative path to `.svg`, `.png`, `.jpg` or `.webp` (max 512 KiB).
- `[ui].entry`: main CSS file relative to the package root.
- `[update].manifest`: optional HTTPS update manifest URL.

A `.kns` package may contain a `[ui]` section, an `[editor]` section, a
`[language]` section, or any combination. Each import location installs the
section(s) it handles.

## CSS contract

The host sets these attributes on the document root:

- `data-ui-style="<id>"` for the active interface style;
- `data-editor-style="<id>"` for the active editor theme;
- `data-theme="light"` or `data-theme="dark"` for the effective appearance.

Interface theme rules should be scoped under `[data-ui-style="<id>"]` and must
not target the source editor:

```css
[data-ui-style="plain"] {
  --bg: #ecece8;
  --pane: #ffffff;
  --fg: #1d1d1b;
  --muted: #6f6f69;
  --border: #d9d9d3;
  --accent: #2b6cb0;
  --accent-fg: #ffffff;
}

[data-ui-style="plain"][data-theme="dark"] {
  --bg: #1b1b19;
  --pane: #242422;
  --fg: #e8e8e3;
  --muted: #9b9b94;
  --border: #383834;
}
```

Editor theme rules should be scoped under `[data-editor-style="<id>"]` and
must not target the application shell. The editor theme owns source-editor
surface colors, syntax colors, gutter, active line, selection and editor
typography; the interface theme owns everything around it.

Rules:

- CSS and static assets only; theme packages never contain executable code.
- Fonts, images and other resources must be local files inside the package.
  Remote `@import` and remote `url(...)` references are rejected.
- Relative `url(...)` references resolve inside the installed package directory.
- A theme should remain usable without overriding every variable; unspecified
  values inherit the built-in defaults.
- Both light and dark modes should be checked unless the theme intentionally
  defines one palette.

## Installation

Installed interface theme packages live in `~/.config/koine/themes/ui/<id>/`
and editor theme packages live in `~/.config/koine/themes/editor/<id>/`
(macOS `~/Library/Application Support/koine/...`, Windows `%APPDATA%\koine\...`).
Imports are validated in a temporary directory and atomically replace an
existing package with the same id in that axis. Removing a theme deletes its
installed directory for that axis.

Package signing, trust and updates follow the same rules as Koine language
packages: optional Ed25519 payload signatures, a shared local trust store,
signer continuity across updates, and SHA-256 verified downloads.
