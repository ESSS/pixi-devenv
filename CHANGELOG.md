# CHANGELOG

## UNRELEASED

* Added `[devenv.exclude-newer-exemptions]` and `[devenv.pypi-exclude-newer-exemptions]` tables, written to the `exemptions` of `[workspace.exclude-newer]` and `[workspace.pypi-exclude-newer]` in the generated `pixi.toml`, which then requires pixi >= 0.84.
* **Breaking:** `[devenv.exclude-newer-overrides]` and `[devenv.pypi-exclude-newer-overrides]` are no longer supported and now raise an error, as pixi deprecated the top-level `[exclude-newer]` and `[pypi-exclude-newer]` tables they were written to (warning on every environment activation). Replace a `"0d"` override with a `"*"` exemption; other durations have no equivalent, constrain the dependency instead. `pixi-devenv update` removes those tables from `pixi.toml`.

## 1.1.0

*2026-09-22*

* Added support for `[devenv.exclude-newer-overrides]` and `[devenv.pypi-exclude-newer-overrides]` tables, letting individual packages override the workspace-wide `exclude-newer` cutoff (e.g. to whitelist internal packages for immediate updates). They are written to the `[exclude-newer]` and `[pypi-exclude-newer]` tables in the generated `pixi.toml`.

## 1.0.0

*2026-05-25*

* Added `--version` CLI option to display current version.
* Added support for `exclude-newer` in `pixi.devenv.toml`: the option propagates to downstream projects, with the most-downstream value winning.
* Now `[devenv.constraints]` are now passed through unchanged to `[constraints]` in the generated `pixi.toml`. 
  Since pixi `0.66` natively supports the `[constraints]` concept, constraints are now passed through unchanged and written to `[constraints]` independently of whether the same package appears in `[dependencies]` or `[pypi-dependencies]`.

## 0.3.1

*2026-02-09*

* [#5](https://github.com/ESSS/pixi-devenv/issues/5): Skip platform-specific environment variables if unsupported by downstream.

## 0.3.0

*2026-02-06*

* [#5](https://github.com/ESSS/pixi-devenv/issues/5): Skip platform-specific configuration if unsupported by downstream.

## 0.2.0

*2025-11-19*

* New `init` command used to generate initial `pixi.devenv.toml` and `pixi.toml` files.

## 0.1.0

*2025-11-06*

* First release.
