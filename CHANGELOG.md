# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/), and this project adheres to
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [2.0.0] - 2026-12-06

### Added

- **Four house styles**: SilkCircuit Wire (day), Foil (evening), Prism
  (live) and Ember (night). One flat, hairline interface at four
  intensities, made to be switched through the day with
  `frontend.set_theme`. Ember remaps every blue and cyan to amber and rose.
- **`--silk-*` variables** on every variant: surfaces, semantic colors and
  a few flags (foil, scanlines, grid, ticks, pixel brightness), so custom
  cards can follow the active theme.
- **Type** for the house styles: Manrope for body and Sora for headings via
  `ha-font-family-body` and `ha-font-family-heading`, with Roboto still in
  the stack. Font files are not shipped by the theme.
- **Current Home Assistant tokens** on every variant: `ha-panel-background`,
  `ha-panel-toolbar-background`, `ha-data-table-background`, the form and
  surface tokens (`ha-color-form-background`, `ha-color-surface-*`) and the
  semantic text tokens (`ha-color-text-*`). Search and text inputs no
  longer fall back to a neutral grey fill.

### Changed

- Flat variants now write literal hex colors where a rule was a plain
  `var(--color-x)`. Home Assistant derives its `--rgb-*` triplets and its
  primary palette only from literal colors, so sliders, switches and other
  controls now pick up the theme's primary color.
- SilkCircuit Auto repeats its core colors inside each mode for the same
  reason.

### Removed

- **The card-mod layer** (sidebar gradient, glow-on-hover cards, the view
  glow and dialog blur). card-mod is no longer maintained and its theme
  hooks stopped loading on Home Assistant 2026.8, so these rules were
  already dead on current releases. The theme needs no plugins now.

## [1.0.1] - 2026-06-28

### Changed

- Harmonized the sidebar selected item to **cyan** (the interaction
  color) instead of a pink that clashed with the purple icons and the
  pink notification badges.
- Refreshed the README hero with a screenshot of the current theme.

## [1.0.0] - 2026-06-28

First tagged release — the electric, femme-forward face of the
[SilkCircuit design language](https://github.com/hyperb1iss/silkcircuit-nvim),
brought to Home Assistant.

### Added

- **Six themes in one file**: SilkCircuit (Neon flagship), Vibrant, Soft, Glow,
  Dawn (light), and Auto, which follows the system light/dark setting — Dawn by
  day, Neon by night.
- **Canonical SilkCircuit palette** across every variant, sourced from
  `silkcircuit-nvim`: electric purple `#e135ff`, neon cyan `#80ffea`, and the
  signature pink glow on deep, near-black backgrounds.
- **Comprehensive Home Assistant coverage**: cards, sidebar, controls, MDC
  inputs and selects, dialogs, badges, climate, energy, and more.
- **Card-mod enhancements**: sidebar gradient, glow-on-hover cards, and hazy
  dialog backdrops.
- **Generator** (`scripts/build_theme.py`) that expands one shared body across
  all variants and self-checks that every `var(--color-*)` token is defined.

[1.0.1]: https://github.com/hyperb1iss/silkcircuit-theme/releases/tag/v1.0.1
[1.0.0]: https://github.com/hyperb1iss/silkcircuit-theme/releases/tag/v1.0.0
