# Koine Theme Package (.kns) Specification

Status: draft. This document describes the planned visual theme package format
for Koine. Koine uses the same `.kns` container for interface themes, document
themes and language packages. Every package declares exactly one kind at the
root of `manifest.toml`.

## Two independent axes

| Axis | Manifest `kind` | Settings import location | Installed directory | Root attribute | Scope |
|---|---|---|---|---|---|
| Interface theme | `"interface"` | Settings -> Appearance -> Interface style | `themes/ui/<id>/` | `data-ui-style="<id>"` | Application shell only |
| Document theme | `"document"` | Settings -> Editor -> Editor theme | `themes/document/<id>/` | `data-document-style="<id>"` | Source editor only |

Selecting an interface theme does not change the document theme and vice versa.
Each axis stores its own selected id. The root `kind` field in `manifest.toml`
is mandatory and determines the target axis; the import entry must match it.
Importing an interface theme from the document/editor theme import location, or
a document theme from the interface style import location, is rejected with an
error before anything is installed. Language packages use `kind = "language"`
and are imported only from the plugins surface. A package declares exactly one
kind.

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
kind = "interface"          # required: interface | document | language
id = "plain"
name = "Plain"
version = "0.1.0"
api = "v1.0"
description = "A quiet, print-like interface style."
authors = ["Koine"]
license = "BSD-2-Clause"
icon = "icon.svg"

[interface]                 # [document] for kind = "document"
entry = "theme.css"

[update]
manifest = "https://raw.githubusercontent.com/koine-editor/koine-themes/main/latest.json"
```

- `kind`: required; `interface`, `document` or `language`. The section name
  must match (`[interface]`, `[document]` or `[language]`).
- `id`: lowercase letters, digits, `.`, `_`, `-`; 1-64 characters.
- `api`: host API version; `v1.0` for the current host.
- `icon`: optional relative path to `.svg`, `.png`, `.jpg` or `.webp` (max 512 KiB).
- `[interface].entry` / `[document].entry`: main CSS file relative to the package root.
- `[update].manifest`: optional HTTPS update manifest URL.

A package must declare exactly one kind and one matching section. Importing a
package through the wrong import location fails with an error; the host never
guesses the kind from CSS/script contents.

## CSS contract

The host sets these attributes on the document root:

- `data-ui-style="<id>"` for the active interface style;
- `data-document-style="<id>"` for the active document/editor theme;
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

Document theme rules should be scoped under `[data-document-style="<id>"]` and
must not target the application shell. The document theme owns source-editor
surface colors, syntax colors, gutter, active line, selection and editor
typography; the interface theme owns everything around it.

Document themes define these variables in light mode and optionally override
them under `[data-document-style="<id>"][data-theme="dark"]`:

```css
:root[data-document-style="plain-code"] {
  --doc-editor-font: "CMU Typewriter Text", ui-monospace, monospace;
  --doc-editor-bg: #f7f4ee;
  --doc-editor-fg: #141414;
  --doc-editor-gutter: #767676;
  --doc-editor-active-line: rgba(0, 0, 0, 0.045);
  --doc-editor-selection: #d8d8d8;
  --doc-syntax-comment: #6b6b6b;
  --doc-syntax-keyword: #7a1f1f;
  --doc-syntax-string: #1f4a1f;
  --doc-syntax-number: #7a3f0f;
  --doc-syntax-function: #3a2a7a;
  --doc-syntax-attr: #7a3f0f;
  --doc-syntax-tag: #1f4a6b;
}
```

The host applies these variables to the CodeMirror editor; omitted variables
fall back to the built-in defaults. The first bundled document theme is
`themes/document/latex-code/` (LaTeX Code).

## Interface icons

An interface theme may bundle its own monochrome SVG icons under
`assets/icons/`. Theme CSS maps logical icon variables inside the interface
scope:

```css
[data-ui-style="plain"] {
  --icon-sidebar: url("./assets/icons/sidebar-toggle.svg");
  --icon-new: url("./assets/icons/document-new.svg");
  --icon-open: url("./assets/icons/document-open.svg");
  --icon-save: url("./assets/icons/document-save.svg");
  --icon-settings: url("./assets/icons/configure.svg");
  --icon-bold: url("./assets/icons/bold.svg");
  --icon-italic: url("./assets/icons/italic.svg");
}
```

The host renders these variables as masks with `currentColor`; a missing
variable falls back to the built-in icon. Known logical names include
`sidebar`, `sidebar-collapse`, `new`, `open`, `save`, `save-as`, `export`,
`settings`, `plugin`, `window`, `close`, `bold`, `italic`, `underline`,
`strike`, `superscript`, `subscript`, `highlight`, `code`, `code-block`,
`link`, `list`, `list-numbered`, `quote`, `delete`, `copy`, `paste`, `search`,
`replace`, `focus`, `more`, `task`, `file`, `folder`, `folder-open`, `image`,
`spellcheck`, `update`, `heading-1`, `heading-2`, `heading-3`, `erase`,
`advanced`, `markdown`, `unfold`, `document-theme`, `keys`, `columns`, `math`, `symbols`,
`appearance`, `editor`, `preview`, `build`, `network`, `developer` and `about`.
Themes declare only the icons they ship. Icon files and their upstream
licenses stay inside the package directory; remote icon URLs are rejected.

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
and document theme packages live in `~/.config/koine/themes/document/<id>/`
(macOS `~/Library/Application Support/koine/...`, Windows `%APPDATA%\koine\...`).
Imports are validated in a temporary directory and atomically replace an
existing package with the same id in that axis. Removing a theme deletes its
installed directory for that axis.

Package signing, trust and updates follow the same rules as Koine language
packages: optional Ed25519 payload signatures, a shared local trust store,
signer continuity across updates, and SHA-256 verified downloads.
