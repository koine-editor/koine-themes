# Koine Themes

Official visual themes for Koine, distributed as `.kns` style packages.

The editor ships with the Koine interface theme as its bundled default look; the same source lives in `themes/ui/koine/`. Themes are split into two
independent axes, each with its own import location:

- **Interface themes** style the application shell (header, toolbar, sidebar,
  dialogs, settings and status bar). Import them in Settings -> Appearance ->
  Interface style.
- **Document themes** style the source editor (colors, syntax highlighting,
  gutters, active line, selection and editor typography). Import them in
  Settings -> Editor -> Editor theme.

Switching one axis never changes the other.

## Status

The `.kns` style package format and editor support are being implemented in
the Koine repository. This repository holds the package specification, tools
and official theme sources.

## Layout

- `themes/ui/<id>/` - interface theme source (`manifest.toml`, `theme.css`, `assets/icons/`, fonts, license)
- `themes/document/<id>/` - document theme source (`manifest.toml`, `theme.css`, assets/fonts, license); first theme: `latex-code`
- `docs/theme-package.md` - `.kns` package format and CSS contract
- `tools/check-themes.py` and `tools/check.sh` - theme source validation
- `latest.json` - update manifest for official theme packages (generated for releases)

## License

BSD-2-Clause, see `LICENSE`. Third-party assets bundled with a theme keep their
own licenses in that theme's directory.
