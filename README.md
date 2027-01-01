# Koine Themes

Official interface themes for Koine, distributed as `.kns` style packages.

The editor ships with its built-in default look. Additional interface styles
are installed from `.kns` packages in Settings -> Appearance -> Interface
style.

## Status

The `.kns` style package format and editor support are being implemented in
the Koine repository. This repository holds the package specification, tools
and official theme sources.

## Layout

- `themes/<id>/` - theme source (`manifest.toml`, `theme.css`, optional `icon.svg`, assets, fonts, license)
- `docs/theme-package.md` - `.kns` package format and CSS contract
- `latest.json` - update manifest for official theme packages (generated for releases)

## License

BSD-2-Clause, see `LICENSE`. Third-party assets bundled with a theme keep their
own licenses in that theme's directory.
