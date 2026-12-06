#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""Generate themes/silkcircuit.yaml — real SilkCircuit for Home Assistant.

Every visual rule lives once in ``BODY`` and resolves through ``var(--color-*)``
CSS variables, so a variant is nothing but its palette block. Home Assistant's
YAML loader has no merge keys, so we expand that one body across every variant
here instead of leaning on anchors.

Two families share that body:

* The classic palettes are the canonical SilkCircuit colors, lifted from the
  source of truth in ``silkcircuit-nvim`` (lua/silkcircuit/variants.lua): Neon,
  Vibrant, Soft, Glow and Dawn. The flagship is purple-primary (#e135ff) with
  the signature pink glow; "SilkCircuit Auto" follows the system light/dark
  setting, pairing Dawn by day with Neon by night.
* The house styles (Wire, Foil, Prism, Ember) are one flat, hairline interface
  at four intensities, meant to be switched through the day with
  ``frontend.set_theme``. They layer ``HOUSE_OVERRIDES`` on the shared body.

Flat themes are written with literal hex values wherever a rule is a plain
``var(--color-x)``. Home Assistant only derives its ``--rgb-*`` triplets and
its primary palette from literal colors, so a theme made of ``var()`` leaves
those at the stock defaults.

Every theme also publishes ``--silk-*`` variables (surfaces, semantic colors
and a few flags) for dashboards and cards that want to follow the active
variant without hardcoding a palette.

Run:  python3 scripts/build_theme.py   (or: uv run scripts/build_theme.py)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "themes" / "silkcircuit.yaml"

# Order palette keys are emitted in. Each is written without the leading `--`
# (HA prepends it), and gets a -rgb triplet so rgba(var(--color-<key>-rgb), a)
# works. The body references them as var(--color-<key>).
TOKEN_ORDER = [
    "primary",
    "primary-light",
    "primary-dark",
    "pink",
    "pink-light",
    "magenta",
    "cyan",
    "cyan-light",
    "green",
    "green-light",
    "yellow",
    "orange",
    "coral",
    "teal",
    "red",
    "text",
    "text-muted",
    "text-disabled",
    "text-on-accent",
    "muted",
    "muted-dark",
    "white",
    "off-white",
    "bg",
    "bg-card",
    "bg-elevated",
    "bg-sidebar",
    "divider",
    "glow",
]

# Canonical SilkCircuit palettes. Core hues match silkcircuit-nvim; backgrounds
# are laddered for HA's card/sidebar/elevated surfaces and text roles invert for
# the light (Dawn) variant.
PALETTES: dict[str, dict[str, str]] = {
    "neon": {
        "primary": "#e135ff",
        "primary-light": "#f2a6ff",
        "primary-dark": "#b06cff",
        "pink": "#ff6ac1",
        "pink-light": "#ff99dd",
        "magenta": "#ff00ff",
        "cyan": "#80ffea",
        "cyan-light": "#b3fff2",
        "green": "#50fa7b",
        "green-light": "#7dffa0",
        "yellow": "#f1fa8c",
        "orange": "#ffb86c",
        "coral": "#ff6ac1",
        "teal": "#4fffb0",
        "red": "#ff6363",
        "text": "#f8f8f2",
        "text-muted": "#c9c2e6",
        "text-disabled": "#8c86a8",
        "text-on-accent": "#12101a",
        "muted": "#8c8cb0",
        "muted-dark": "#5a5a7a",
        "white": "#ffffff",
        "off-white": "#f0f0ff",
        "bg": "#12101a",
        "bg-card": "#1a162a",
        "bg-elevated": "#221c34",
        "bg-sidebar": "#0a0812",
        "divider": "#332b4d",
        "glow": "#ff6ac1",
    },
    "vibrant": {
        "primary": "#ff00ff",
        "primary-light": "#ff66ff",
        "primary-dark": "#c200c2",
        "pink": "#ff00cc",
        "pink-light": "#ff66dd",
        "magenta": "#ff00ff",
        "cyan": "#00ffcc",
        "cyan-light": "#66ffe0",
        "green": "#00ff66",
        "green-light": "#66ff99",
        "yellow": "#ffcc00",
        "orange": "#ff00aa",
        "coral": "#f78c6c",
        "teal": "#00ffaa",
        "red": "#ff3366",
        "text": "#f8f8f2",
        "text-muted": "#d0c5e0",
        "text-disabled": "#8c86a8",
        "text-on-accent": "#0f0c1a",
        "muted": "#7a7a9c",
        "muted-dark": "#4a4a68",
        "white": "#ffffff",
        "off-white": "#f5f0ff",
        "bg": "#0f0c1a",
        "bg-card": "#171225",
        "bg-elevated": "#1f1733",
        "bg-sidebar": "#08060f",
        "divider": "#2e2348",
        "glow": "#ff00cc",
    },
    "soft": {
        "primary": "#e892ff",
        "primary-light": "#f1b8ff",
        "primary-dark": "#c06edd",
        "pink": "#ff99dd",
        "pink-light": "#ffc2ff",
        "magenta": "#ff99ff",
        "cyan": "#99ffee",
        "cyan-light": "#c2fff5",
        "green": "#66ff99",
        "green-light": "#99ffbb",
        "yellow": "#ffe699",
        "orange": "#ffb38c",
        "coral": "#ff99dd",
        "teal": "#80ffcc",
        "red": "#ff6677",
        "text": "#f0ecf8",
        "text-muted": "#c8c0db",
        "text-disabled": "#8c86a8",
        "text-on-accent": "#1a1626",
        "muted": "#8c8cb0",
        "muted-dark": "#5a5a7a",
        "white": "#ffffff",
        "off-white": "#f5f0ff",
        "bg": "#1a1626",
        "bg-card": "#241f33",
        "bg-elevated": "#2e2845",
        "bg-sidebar": "#141220",
        "divider": "#3e3456",
        "glow": "#ff99dd",
    },
    "glow": {
        "primary": "#ff00ff",
        "primary-light": "#ff66ff",
        "primary-dark": "#cc66ff",
        "pink": "#ff66ff",
        "pink-light": "#ff99ff",
        "magenta": "#ff00ff",
        "cyan": "#00ffff",
        "cyan-light": "#66ffff",
        "green": "#00ff00",
        "green-light": "#66ff66",
        "yellow": "#ffff00",
        "orange": "#ff66ff",
        "coral": "#ff66ff",
        "teal": "#00ffcc",
        "red": "#ff0066",
        "text": "#ffffff",
        "text-muted": "#cc99ff",
        "text-disabled": "#9977bb",
        "text-on-accent": "#000000",
        "muted": "#666666",
        "muted-dark": "#444444",
        "white": "#ffffff",
        "off-white": "#f0e6ff",
        "bg": "#0a0816",
        "bg-card": "#14091f",
        "bg-elevated": "#1a0033",
        "bg-sidebar": "#000000",
        "divider": "#2a0a44",
        "glow": "#ff00ff",
    },
    "dawn": {
        "primary": "#7e2bd5",
        "primary-light": "#9654e0",
        "primary-dark": "#5e1ba8",
        "pink": "#b40077",
        "pink-light": "#c04a8f",
        "magenta": "#b40077",
        "cyan": "#007f8e",
        "cyan-light": "#009fae",
        "green": "#2d8659",
        "green-light": "#38a169",
        "yellow": "#a88600",
        "orange": "#c05621",
        "coral": "#c74a8c",
        "teal": "#1f9e7a",
        "red": "#c1272d",
        "text": "#2b2540",
        "text-muted": "#5a4d6e",
        "text-disabled": "#8e84a8",
        "text-on-accent": "#ffffff",
        "muted": "#8e84a8",
        "muted-dark": "#6b5f80",
        "white": "#ffffff",
        "off-white": "#faf8ff",
        "bg": "#faf8ff",
        "bg-card": "#ffffff",
        "bg-elevated": "#f1ecff",
        "bg-sidebar": "#f1ecff",
        "divider": "#e0d6f5",
        "glow": "#b40077",
    },
    # ---- House styles: one flat, hairline interface at four intensities ----
    # Wire is the day style: panels lifted a step, text at full strength.
    "wire": {
        "primary": "#e135ff",
        "primary-light": "#f2a6ff",
        "primary-dark": "#b06cff",
        "pink": "#ff6ac1",
        "pink-light": "#ff99dd",
        "magenta": "#ff00ff",
        "cyan": "#80ffea",
        "cyan-light": "#b3fff2",
        "green": "#50fa7b",
        "green-light": "#7dffa0",
        "yellow": "#f1fa8c",
        "orange": "#ffb86c",
        "coral": "#ff6ac1",
        "teal": "#4fffb0",
        "red": "#ff6363",
        "text": "#f4f2fb",
        "text-muted": "#d6d0ee",
        "text-disabled": "#6c6c90",
        "text-on-accent": "#12001a",
        "muted": "#9c9cc0",
        "muted-dark": "#5a5a7a",
        "white": "#ffffff",
        "off-white": "#f4f2fb",
        "bg": "#0a0812",
        "bg-card": "#151225",
        "bg-elevated": "#1e1a32",
        "bg-sidebar": "#151225",
        "divider": "#34305a",
        "glow": "#e135ff",
    },
    # Foil is the evening style and the house default.
    "foil": {
        "primary": "#e135ff",
        "primary-light": "#f2a6ff",
        "primary-dark": "#b06cff",
        "pink": "#ff6ac1",
        "pink-light": "#ff99dd",
        "magenta": "#ff00ff",
        "cyan": "#80ffea",
        "cyan-light": "#b3fff2",
        "green": "#50fa7b",
        "green-light": "#7dffa0",
        "yellow": "#f1fa8c",
        "orange": "#ffb86c",
        "coral": "#ff6ac1",
        "teal": "#4fffb0",
        "red": "#ff6363",
        "text": "#eceaf6",
        "text-muted": "#c9c2e6",
        "text-disabled": "#5a5a7a",
        "text-on-accent": "#12001a",
        "muted": "#8c8cb0",
        "muted-dark": "#5a5a7a",
        "white": "#ffffff",
        "off-white": "#eceaf6",
        "bg": "#0a0812",
        "bg-card": "#12101a",
        "bg-elevated": "#1a162a",
        "bg-sidebar": "#12101a",
        "divider": "#2a2440",
        "glow": "#e135ff",
    },
    # Ember is the night style: a near-black field, warm text, and every blue
    # and cyan remapped to amber and rose so nothing on screen can wake a room.
    "ember": {
        "primary": "#a02a8c",
        "primary-light": "#c96ab8",
        "primary-dark": "#6e1c60",
        "pink": "#ff6a8a",
        "pink-light": "#ff9aae",
        "magenta": "#a02a8c",
        "cyan": "#ff9a6c",
        "cyan-light": "#ffb894",
        "green": "#8a9a5c",
        "green-light": "#a3b277",
        "yellow": "#c9a35c",
        "orange": "#ff9a6c",
        "coral": "#ff6a8a",
        "teal": "#8a9a5c",
        "red": "#ff6363",
        "text": "#c79aa6",
        "text-muted": "#9a7684",
        "text-disabled": "#4a3844",
        "text-on-accent": "#e8b8c8",
        "muted": "#6e5464",
        "muted-dark": "#4a3844",
        "white": "#e8d8dc",
        "off-white": "#d8c0c8",
        "bg": "#050308",
        "bg-card": "#0a070e",
        "bg-elevated": "#120c16",
        "bg-sidebar": "#0a070e",
        "divider": "#1c1220",
        "glow": "#a02a8c",
    },
}
# Prism is Foil's palette with the loud flags on (grid floor, corner ticks).
PALETTES["prism"] = dict(PALETTES["foil"])

# Themes registered in the HA picker. (display name, palette key).
FLAT_THEMES = [
    ("SilkCircuit", "neon"),
    ("SilkCircuit Vibrant", "vibrant"),
    ("SilkCircuit Soft", "soft"),
    ("SilkCircuit Glow", "glow"),
    ("SilkCircuit Dawn", "dawn"),
    ("SilkCircuit Wire", "wire"),
    ("SilkCircuit Foil", "foil"),
    ("SilkCircuit Prism", "prism"),
    ("SilkCircuit Ember", "ember"),
]
# The house styles: the same flat interface, switched through the day.
HOUSE_STYLES = ("wire", "foil", "prism", "ember")
# Auto follows the OS light/dark setting: Dawn by day, Neon by night.
AUTO_NAME = "SilkCircuit Auto"

# Each flat variant declares its appearance via an empty `modes:` marker (the
# Catppuccin trick). Without it HA applies light MDC component defaults, so
# selects and text fields render with a white fill regardless of the palette.
APPEARANCE = {
    "neon": "dark",
    "vibrant": "dark",
    "soft": "dark",
    "glow": "dark",
    "dawn": "light",
    "wire": "dark",
    "foil": "dark",
    "prism": "dark",
    "ember": "dark",
}

# All visual rules. Resolves entirely through var(--color-*), so it is identical
# for every variant. Authored at indent 2 (theme level), one `key: value` per
# line, which is what lets override_body() and resolve_literals() work on it.
BODY = """\
  # ============================================
  # CORE COLORS — purple primary, pink emphasis
  # ============================================
  primary-color: var(--color-primary)
  light-primary-color: var(--color-primary-light)
  dark-primary-color: var(--color-primary-dark)
  accent-color: var(--color-pink)
  light-accent-color: var(--color-pink-light)
  secondary-color: var(--color-cyan)

  # Dashboard-facing palette aliases
  purple-color: var(--color-primary)
  pink-color: var(--color-pink)
  light-pink-color: var(--color-pink-light)
  dark-pink-color: var(--color-primary-dark)
  magenta-color: var(--color-magenta)
  blue-color: var(--color-cyan)
  cyan-color: var(--color-cyan)
  green-color: var(--color-green)
  yellow-color: var(--color-yellow)
  red-color: var(--color-red)
  orange-color: var(--color-orange)
  coral-color: var(--color-coral)
  teal-color: var(--color-teal)

  # Status
  info-color: var(--color-cyan)
  success-color: var(--color-green)
  warning-color: var(--color-yellow)
  error-color: var(--color-red)

  # ============================================
  # BACKGROUNDS
  # ============================================
  primary-background-color: var(--color-bg)
  secondary-background-color: var(--color-bg-card)
  card-background-color: var(--color-bg-card)
  ha-card-background: var(--color-bg-card)
  divider-color: var(--color-divider)
  paper-dialog-background-color: var(--color-bg-card)
  markdown-code-background-color: var(--color-bg-elevated)
  code-editor-background-color: var(--color-bg-elevated)
  material-background-color: var(--color-bg-card)
  material-secondary-background-color: var(--color-bg-elevated)
  table-row-background-color: var(--color-bg-card)
  table-row-alternative-background-color: var(--color-bg-elevated)
  data-table-background-color: var(--color-bg)

  # Panel surfaces (Home Assistant 2026.11+). Older releases ignore these.
  ha-panel-background: var(--color-bg)
  ha-panel-toolbar-background: var(--color-bg)
  ha-data-table-background: var(--color-bg)

  # Form fields and surfaces of the post-Material components. Without these
  # the search and text inputs fall back to a neutral grey fill.
  ha-color-form-background: var(--color-bg-elevated)
  ha-color-form-background-hover: var(--color-divider)
  ha-color-form-background-disabled: var(--color-bg)
  ha-color-surface-default: var(--color-bg-card)
  ha-color-surface-low: var(--color-bg)
  ha-color-on-surface-default: var(--color-text)
  ha-color-border-neutral-quiet: var(--color-divider)
  ha-color-border-neutral-normal: var(--color-muted-dark)
  ha-color-text-primary: var(--color-text)
  ha-color-text-secondary: var(--color-text-muted)
  ha-color-text-disabled: var(--color-text-disabled)
  ha-color-text-link: var(--color-primary)
  ha-color-focus: var(--color-cyan)

  # ============================================
  # TEXT — roles invert for the light (Dawn) variant
  # ============================================
  text-primary-color: var(--color-text)
  primary-text-color: var(--color-text)
  text-secondary-color: var(--color-text-muted)
  secondary-text-color: var(--color-text-muted)
  text-accent-color: var(--color-text-on-accent)
  text-dark-color: var(--color-text-on-accent)
  text-very-light-color: var(--color-text)
  disabled-text-color: var(--color-text-disabled)
  app-header-text-color: var(--color-text)
  paper-card-header-color: var(--color-text)
  paper-card-header-text-color: var(--color-text)
  paper-font-headline_-_color: var(--color-text)
  paper-font-subhead_-_color: var(--color-text-muted)
  paper-font-body1_-_color: var(--color-text)
  paper-font-caption_-_color: var(--color-text-muted)
  paper-grey-50: var(--color-text)
  paper-grey-200: var(--color-bg-card)

  # ============================================
  # SIDEBAR & HEADER
  # ============================================
  sidebar-background-color: var(--color-bg-sidebar)
  sidebar-icon-color: var(--color-primary)
  sidebar-text-color: var(--color-text)
  sidebar-selected-background-color: rgba(var(--color-cyan-rgb), 0.18)
  sidebar-selected-icon-color: var(--color-cyan)
  sidebar-selected-text-color: var(--color-cyan)
  app-header-background-color: var(--color-bg)
  app-header-edit-background-color: rgba(var(--color-primary-rgb), 0.3)
  paper-drawer-background-color: var(--color-bg-sidebar)
  paper-drawer-text-color: var(--color-text)
  paper-drawer-selected-color: var(--color-primary)
  paper-menu-background-color: var(--color-bg-card)
  paper-menu-color: var(--color-text)
  paper-menu-disabled-color: var(--color-text-disabled)

  # ============================================
  # CARDS & STATE
  # ============================================
  ha-card-border-radius: "12px"
  ha-card-box-shadow: "0 2px 4px 0 rgba(0,0,0,0.16), 0 2px 10px 0 rgba(0,0,0,0.12), 0 0 12px rgba(var(--color-glow-rgb), 0.3)"
  paper-card-background-color: var(--color-bg-card)
  state-icon-color: var(--color-primary)
  state-icon-active-color: var(--color-pink)
  state-icon-unavailable-color: var(--color-muted-dark)
  state-on-color: var(--color-green)
  state-off-color: var(--color-red)
  state-idle-color: var(--color-cyan)
  state-standby-color: var(--color-orange)
  state-unknown-color: var(--color-muted)
  paper-item-icon-color: var(--color-primary)
  paper-item-icon-active-color: var(--color-pink)
  paper-item-icon_-_color: var(--color-primary)
  paper-item-min-height: "36px"
  paper-item-selected_-_background-color: rgba(var(--color-primary-rgb), 0.3)
  paper-item-selected_-_color: var(--color-text)
  paper-item-hover_-_background-color: rgba(var(--color-primary-rgb), 0.1)
  paper-item-focused_-_background-color: rgba(var(--color-primary-rgb), 0.1)
  paper-item-focused-before_-_opacity: "0.12"
  paper-icon-item_-_background-color: "transparent"

  # ============================================
  # CONTROLS — sliders, switches, toggles
  # ============================================
  paper-slider-knob-color: var(--color-primary)
  paper-slider-knob-start-color: var(--color-muted)
  paper-slider-pin-color: var(--color-primary)
  paper-slider-active-color: var(--color-primary)
  paper-slider-secondary-color: var(--color-pink)
  paper-slider-container-color: rgba(var(--color-muted-rgb), 0.4)
  switch-checked-button-color: var(--color-primary)
  switch-checked-track-color: rgba(var(--color-primary-rgb), 0.6)
  switch-unchecked-button-color: var(--color-muted)
  switch-unchecked-track-color: rgba(var(--color-muted-rgb), 0.4)
  paper-toggle-button-checked-button-color: var(--color-primary)
  paper-toggle-button-checked-bar-color: rgba(var(--color-primary-rgb), 0.6)
  paper-toggle-button-unchecked-button-color: var(--color-muted)
  paper-toggle-button-unchecked-bar-color: rgba(var(--color-muted-rgb), 0.4)
  paper-progress-active-color: var(--color-primary)
  paper-progress-container-color: rgba(var(--color-muted-rgb), 0.4)
  paper-progress-disabled-active-color: var(--color-text-disabled)
  paper-progress-secondary-color: var(--color-pink)
  paper-spinner-color: var(--color-primary)
  paper-spinner-layer-1-color: var(--color-primary)
  paper-spinner-layer-2-color: var(--color-green)
  paper-spinner-layer-3-color: var(--color-pink)
  paper-spinner-layer-4-color: var(--color-cyan)

  # ============================================
  # DROPDOWNS, MENUS & TABS
  # ============================================
  paper-listbox-background-color: var(--color-bg-card)
  paper-listbox-color: var(--color-text)
  paper-dropdown-menu-color: var(--color-text)
  paper-dropdown-menu-label-color: var(--color-text-muted)
  input-dropdown-icon-color: var(--color-primary)
  mdc-select-fill-color: var(--color-bg-elevated)
  mdc-select-ink-color: var(--color-text)
  mdc-select-label-ink-color: var(--color-text-muted)
  mdc-select-idle-line-color: var(--color-primary)
  mdc-select-dropdown-icon-color: var(--color-primary)
  mdc-select-hover-line-color: var(--color-pink)
  mdc-text-field-fill-color: var(--color-bg-elevated)
  mdc-text-field-disabled-fill-color: var(--color-bg)
  mdc-text-field-ink-color: var(--color-text)
  mdc-text-field-label-ink-color: var(--color-text)
  paper-tabs-selection-bar-color: var(--color-primary)
  paper-tab-ink: var(--color-primary)
  paper-tabs-container-color: "transparent"
  paper-tabs-content-container_-_background-color: "transparent"
  paper-tabs-selection-bar_-_border-color: var(--color-primary)

  # ============================================
  # FORMS & INPUTS
  # ============================================
  input-background-color: var(--color-bg-elevated)
  input-fill-color: var(--color-bg-elevated)
  input-ink-color: var(--color-text)
  input-label-ink-color: var(--color-text-muted)
  input-disabled-ink-color: var(--color-text-disabled)
  input-disabled-fill-color: var(--color-bg)
  input-idle-line-color: var(--color-primary)
  input-hover-line-color: var(--color-pink)
  input-disabled-line-color: var(--color-muted-dark)
  input-outlined-idle-border-color: var(--color-primary)
  input-outlined-hover-border-color: var(--color-pink)
  input-outlined-disabled-border-color: var(--color-muted-dark)
  paper-input-container-color: var(--color-text-muted)
  paper-input-container-focus-color: var(--color-primary)
  paper-input-container-invalid-color: var(--color-red)
  paper-input-container-input-color: var(--color-text)
  paper-checkbox-checkmark-color: var(--color-text-on-accent)
  paper-checkbox-checked-color: var(--color-primary)
  paper-checkbox-checked-ink-color: var(--color-primary)
  paper-checkbox-unchecked-color: var(--color-primary)
  paper-checkbox-unchecked-ink-color: var(--color-primary)
  paper-checkbox-label-color: var(--color-text)
  paper-checkbox-label-checked-color: var(--color-text)
  paper-checkbox-disabled-color: var(--color-muted-dark)
  paper-checkbox-disabled-ink-color: var(--color-muted-dark)
  mdc-checkbox-unchecked-color: var(--color-muted)
  paper-radio-button-checked-color: var(--color-primary)
  paper-radio-button-checked-ink-color: var(--color-primary)
  paper-radio-button-unchecked-color: var(--color-primary)
  paper-radio-button-unchecked-ink-color: var(--color-primary)
  paper-radio-button-label-color: var(--color-text)
  paper-radio-button-disabled-color: var(--color-muted-dark)
  paper-button-active-keyboard-focus-background: rgba(var(--color-primary-rgb), 0.3)
  paper-button-disabled-text-color: var(--color-text-disabled)
  paper-button-disabled_-_background-color: rgba(var(--color-muted-rgb), 0.15)
  paper-button-disabled_-_color: var(--color-text-disabled)
  paper-button-raised-keyboard-focus_-_background-color: rgba(var(--color-primary-rgb), 0.2)
  paper-dialog-button-color: var(--color-primary)

  # ============================================
  # MDC THEMING
  # ============================================
  mdc-theme-primary: var(--color-primary)
  mdc-theme-secondary: var(--color-pink)
  mdc-theme-background: var(--color-bg)
  mdc-theme-surface: var(--color-bg-card)
  mdc-theme-on-primary: var(--color-text-on-accent)
  mdc-theme-on-secondary: var(--color-text-on-accent)
  mdc-theme-on-surface: var(--color-text)

  # ============================================
  # CHIPS, DIALOGS, BADGES
  # ============================================
  paper-chip-background-color: var(--color-bg-card)
  paper-chip-icon-color: var(--color-primary)
  paper-chip-text-color: var(--color-text)
  paper-chip-selected-background-color: rgba(var(--color-primary-rgb), 0.3)
  paper-chip-selected-text-color: var(--color-text)
  paper-toast-background-color: var(--color-bg-card)
  paper-datepicker-ink-color: var(--color-text)
  paper-datepicker-accent-color: var(--color-primary)
  paper-datepicker-toggled-color: var(--color-primary)
  paper-datepicker-disabled-color: var(--color-muted-dark)
  paper-datepicker-calendar-color: var(--color-bg-card)
  label-badge-red: var(--color-red)
  label-badge-green: var(--color-green)
  label-badge-blue: var(--color-cyan)
  label-badge-yellow: var(--color-yellow)
  label-badge-gray: var(--color-muted)
  label-badge-text-color: var(--color-text)
  label-badge-background-color: rgba(var(--color-bg-card-rgb), 0.8)

  # ============================================
  # DOMAIN-SPECIFIC
  # ============================================
  energy-grid-consumption-color: var(--color-red)
  energy-grid-return-color: var(--color-green)
  energy-solar-color: var(--color-yellow)
  energy-battery-in-color: var(--color-cyan)
  energy-battery-out-color: var(--color-orange)
  energy-gas-color: var(--color-red)
  energy-water-color: var(--color-cyan)
  history-graph-color: var(--color-pink)
  light-color: var(--color-yellow)
  logbook-entry-color: var(--color-pink)
  media-upload-hover-color: rgba(var(--color-primary-rgb), 0.3)
  mini-media-player-base-color: var(--color-text)
  mini-media-player-accent-color: var(--color-pink)
  svg-card-presets-color: var(--color-text)
  weather-day-color: var(--color-yellow)
  weather-night-color: var(--color-cyan)
  climate-heat-color: var(--color-red)
  climate-cool-color: var(--color-cyan)
  climate-fan-only-color: var(--color-green)
  climate-auto-color: var(--color-primary)
  climate-dry-color: var(--color-orange)
  climate-idle-color: var(--color-text-muted)
  climate-off-color: var(--color-muted-dark)
  plant-ok-color: var(--color-green)
  plant-problem-color: var(--color-red)
  scrollbar-thumb-color: var(--color-divider)
"""


# What the house styles change on top of the shared body: flat panels, hairline
# borders, no shadows or glow. Purple is selected, cyan is interactive, green is
# fine and red is wrong; "off" is quiet, not an error. Keys already in BODY are
# replaced in place, the rest are appended.
HOUSE_OVERRIDES: dict[str, str] = {
    "accent-color": "var(--color-cyan)",
    "light-accent-color": "var(--color-cyan-light)",
    "ha-card-border-radius": '"8px"',
    "ha-card-box-shadow": '"none"',
    "ha-card-border-width": '"1px"',
    "ha-card-border-color": "var(--color-divider)",
    "app-header-border-bottom": '"1px solid var(--color-divider)"',
    "sidebar-icon-color": "var(--color-muted)",
    "sidebar-selected-background-color": "var(--color-bg-elevated)",
    "sidebar-selected-icon-color": "var(--color-primary)",
    "sidebar-selected-text-color": "var(--color-primary)",
    "state-icon-color": "var(--color-muted)",
    "state-icon-active-color": "var(--color-cyan)",
    "state-on-color": "var(--color-cyan)",
    "state-off-color": "var(--color-muted-dark)",
    "paper-item-icon-color": "var(--color-muted)",
    "paper-item-icon-active-color": "var(--color-cyan)",
    "paper-item-icon_-_color": "var(--color-muted)",
    "paper-slider-knob-color": "var(--color-cyan)",
    "paper-slider-pin-color": "var(--color-cyan)",
    "paper-slider-active-color": "var(--color-cyan)",
    "paper-slider-secondary-color": "var(--color-primary)",
    "switch-checked-button-color": "var(--color-bg)",
    "switch-checked-track-color": "var(--color-cyan)",
    "paper-toggle-button-checked-button-color": "var(--color-bg)",
    "paper-toggle-button-checked-bar-color": "var(--color-cyan)",
    "mdc-theme-secondary": "var(--color-cyan)",
    "history-graph-color": "var(--color-coral)",
    "logbook-entry-color": "var(--color-coral)",
    "mini-media-player-accent-color": "var(--color-cyan)",
    # Type: Manrope for words, Sora for headings. The theme only names the
    # families; the files are served by whatever dashboard bundle uses them,
    # and Roboto stays in the stack so nothing changes where they are absent.
    "ha-font-family-body": "'\"Manrope\", Roboto, Noto, sans-serif'",
    "ha-font-family-heading": '\'"Sora", "Manrope", Roboto, Noto, sans-serif\'',
    "ha-card-header-font-family": "var(--ha-font-family-heading)",
}

# Prism only: the grid floor behind every panel.
PRISM_PANEL_BACKGROUND = (
    '"linear-gradient(rgba(225, 53, 255, 0.07) 1px, transparent 1px) 0 0 / 100% 40px, '
    "linear-gradient(90deg, rgba(128, 255, 234, 0.05) 1px, transparent 1px) 0 0 / 40px 100%, "
    '#0a0812"'
)

# --silk-* variables: the contract with dashboards and cards. Classic variants
# map them from their palette; house styles pin the exact interface values.
SILK_ORDER = [
    "silk-style",
    "silk-bg",
    "silk-panel",
    "silk-raise",
    "silk-line",
    "silk-line-strong",
    "silk-fg",
    "silk-dim",
    "silk-mute",
    "silk-purple",
    "silk-cyan",
    "silk-coral",
    "silk-yellow",
    "silk-green",
    "silk-red",
    "silk-on-accent",
    "silk-select",
    "silk-select-ink",
    "silk-foil",
    "silk-scan",
    "silk-grid",
    "silk-ticks",
    "silk-pixel-brightness",
    "silk-pixel-saturation",
]
SILK_DEFAULT: dict[str, str] = {
    "silk-style": '"classic"',
    "silk-bg": "var(--color-bg)",
    "silk-panel": "var(--color-bg-card)",
    "silk-raise": "var(--color-bg-elevated)",
    "silk-line": "var(--color-divider)",
    "silk-line-strong": "var(--color-muted-dark)",
    "silk-fg": "var(--color-text)",
    "silk-dim": "var(--color-muted)",
    "silk-mute": "var(--color-muted-dark)",
    "silk-purple": "var(--color-primary)",
    "silk-cyan": "var(--color-cyan)",
    "silk-coral": "var(--color-coral)",
    "silk-yellow": "var(--color-yellow)",
    "silk-green": "var(--color-green)",
    "silk-red": "var(--color-red)",
    "silk-on-accent": "var(--color-text-on-accent)",
    "silk-select": "var(--color-primary)",
    "silk-select-ink": "var(--color-text-on-accent)",
    # Flags are "1" or "0": foil edges on live things, scanlines on pixel
    # fields, the grid floor, corner ticks. Brightness and saturation scale
    # any pixels a card draws itself.
    "silk-foil": '"1"',
    "silk-scan": '"1"',
    "silk-grid": '"0"',
    "silk-ticks": '"0"',
    "silk-pixel-brightness": '"1"',
    "silk-pixel-saturation": '"1"',
}
SILK_STYLE: dict[str, dict[str, str]] = {
    "wire": {
        "silk-style": '"wire"',
        "silk-line-strong": '"#474070"',
        "silk-foil": '"0"',
        "silk-scan": '"0"',
    },
    "foil": {
        "silk-style": '"foil"',
        "silk-line-strong": '"#3a3358"',
    },
    "prism": {
        "silk-style": '"prism"',
        "silk-line-strong": '"#3a3358"',
        "silk-grid": '"1"',
        "silk-ticks": '"1"',
    },
    "ember": {
        "silk-style": '"ember"',
        "silk-line-strong": '"#2a1a2e"',
        "silk-select": '"#5a1a52"',
        "silk-select-ink": '"#e8b8c8"',
        "silk-foil": '"0"',
        "silk-scan": '"0"',
        "silk-pixel-brightness": '"0.5"',
        "silk-pixel-saturation": '"0.75"',
    },
}

# Rules HA needs as literal colors even in the Auto theme, whose body has to
# stay on var() because its palette swaps per mode. Repeated inside each mode.
AUTO_LITERALS = [
    ("primary-color", "primary"),
    ("accent-color", "pink"),
    ("primary-text-color", "text"),
    ("secondary-text-color", "text-muted"),
    ("primary-background-color", "bg"),
    ("card-background-color", "bg-card"),
]

KEY_RE = re.compile(r"^  ([A-Za-z0-9_-]+): (.*)$")
LITERAL_RE = re.compile(r"^(\s+[A-Za-z0-9_-]+): var\(--color-([a-z-]+)\)\s*$")


def hex_to_rgb(value: str) -> str:
    """'#e135ff' -> '225, 53, 255'."""
    h = value.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"expected 6-digit hex, got {value!r}")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return f"{r}, {g}, {b}"


def color_block(palette_key: str, indent: int) -> str:
    """Emit color tokens for a variant.

    Keys are written WITHOUT the leading `--`: HA prepends it to every theme
    key, so `color-bg-card: ...` becomes the CSS var `--color-bg-card` that the
    body references as `var(--color-bg-card)`. Defining the key as `--color-...`
    instead double-prefixes it and nothing resolves (white-on-white).
    """
    pal = PALETTES[palette_key]
    missing = [k for k in TOKEN_ORDER if k not in pal]
    if missing:
        raise ValueError(f"palette {palette_key!r} missing tokens: {missing}")
    sp = " " * indent
    lines = [f"{sp}# SilkCircuit {palette_key} palette"]
    for key in TOKEN_ORDER:
        hexv = pal[key]
        lines.append(f'{sp}color-{key}: "{hexv}"')
        lines.append(f'{sp}color-{key}-rgb: "{hex_to_rgb(hexv)}"')
    return "\n".join(lines) + "\n"


def override_body(body: str, overrides: dict[str, str], heading: str) -> str:
    """Replace keys the body already has, append the ones it does not.

    HA rejects duplicate YAML keys, so an override can never be a second line.
    """
    seen: set[str] = set()
    out: list[str] = []
    for line in body.splitlines():
        m = KEY_RE.match(line)
        if m and m.group(1) in overrides:
            out.append(f"  {m.group(1)}: {overrides[m.group(1)]}")
            seen.add(m.group(1))
        else:
            out.append(line)
    extra = [k for k in overrides if k not in seen]
    if extra:
        bar = "  # " + "=" * 44
        out += ["", bar, f"  # {heading}", bar]
        out += [f"  {k}: {overrides[k]}" for k in extra]
    return "\n".join(out) + "\n"


def silk_block(palette_key: str | None) -> str:
    """The --silk-* contract for one theme (None = the Auto theme)."""
    values = dict(SILK_DEFAULT)
    values.update(SILK_STYLE.get(palette_key or "", {}))
    bar = "  # " + "=" * 44
    lines = ["", bar, "  # SILK — variables for dashboards and cards", bar]
    lines += [f"  {key}: {values[key]}" for key in SILK_ORDER]
    return "\n".join(lines) + "\n"


def resolve_literals(block: str, palette_key: str) -> str:
    """Turn `key: var(--color-x)` into `key: "#hex"` for a single-palette theme.

    HA derives --rgb-<key> and its primary palette only from literal colors.
    rgba(var(--color-x-rgb), a) values are left alone.
    """
    pal = PALETTES[palette_key]
    out: list[str] = []
    for line in block.splitlines():
        m = LITERAL_RE.match(line)
        if m and m.group(2) in pal:
            out.append(f'{m.group(1)}: "{pal[m.group(2)]}"')
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def body_for(palette_key: str | None) -> str:
    """The rule body for one theme, before literal resolution."""
    body = BODY
    if palette_key in HOUSE_STYLES:
        overrides = dict(HOUSE_OVERRIDES)
        if palette_key == "prism":
            overrides["ha-panel-background"] = PRISM_PANEL_BACKGROUND
        body = override_body(
            body, overrides, "HOUSE STYLE — flat panels, hairlines, Sora and Manrope"
        )
    return body.rstrip("\n") + "\n" + silk_block(palette_key)


def reindent(block: str, spaces: int) -> str:
    """Shift a 2-space-indented block to a deeper indent (for modes nesting)."""
    pad = " " * (spaces - 2)
    return "".join(
        (pad + line if line.strip() else line)
        for line in block.splitlines(keepends=True)
    )


def mode_block(palette_key: str) -> str:
    """One Auto mode: its palette plus the literals HA has to see as colors."""
    pal = PALETTES[palette_key]
    block = color_block(palette_key, indent=2)
    block += "".join(f'  {key}: "{pal[token]}"\n' for key, token in AUTO_LITERALS)
    return reindent(block, 6)


def check_tokens() -> None:
    """Every var(--color-*) referenced anywhere must exist in every palette."""
    sources = [BODY, *HOUSE_OVERRIDES.values(), *SILK_DEFAULT.values()]
    referenced: set[str] = set()
    for text in sources:
        referenced |= set(
            re.findall(r"var\(--color-([a-zA-Z0-9_-]+?)(?:-rgb)?\)", text)
        )
    unknown = referenced - set(TOKEN_ORDER)
    if unknown:
        raise SystemExit(f"rules reference undefined color tokens: {sorted(unknown)}")
    body_keys = [m.group(1) for m in map(KEY_RE.match, BODY.splitlines()) if m]
    dupes = sorted({k for k in body_keys if body_keys.count(k) > 1})
    if dupes:
        raise SystemExit(f"BODY defines keys twice: {dupes}")
    clash = sorted(set(body_keys) & set(SILK_ORDER))
    if clash:
        raise SystemExit(f"BODY must not define silk variables: {clash}")
    if set(SILK_ORDER) != set(SILK_DEFAULT):
        raise SystemExit("SILK_ORDER and SILK_DEFAULT disagree")


def build() -> str:
    check_tokens()
    out = [
        "# SilkCircuit — a neon dream for Home Assistant",
        "#",
        "# GENERATED FILE — do not edit by hand.",
        "# Source of truth: scripts/build_theme.py (palettes from silkcircuit-nvim).",
        "# Regenerate:  python3 scripts/build_theme.py",
        "#",
        "# Classic: SilkCircuit (neon), Vibrant, Soft, Glow, Dawn (light), Auto.",
        "# House styles: Wire (day), Foil (evening), Prism (live), Ember (night).",
        "",
    ]
    for name, key in FLAT_THEMES:
        out.append(f"{name}:")
        out.append(color_block(key, indent=2).rstrip("\n"))
        out.append(resolve_literals(body_for(key), key).rstrip("\n"))
        out.append("  modes:")
        out.append(f"    {APPEARANCE[key]}: {{}}")
        out.append("")

    # Auto: shared body at theme level, palette swapped per light/dark mode.
    out.append(f"{AUTO_NAME}:")
    out.append(body_for(None).rstrip("\n"))
    out.append("  modes:")
    out.append("    dark:")
    out.append(mode_block("neon").rstrip("\n"))
    out.append("    light:")
    out.append(mode_block("dawn").rstrip("\n"))
    out.append("")
    return "\n".join(out) + "\n"


def main() -> int:
    content = build()
    OUT.write_text(content, encoding="utf-8")
    theme_count = len(FLAT_THEMES) + 1
    print(
        f"✨ wrote {OUT.relative_to(OUT.parent.parent)} — {theme_count} themes, {len(content.splitlines())} lines"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
