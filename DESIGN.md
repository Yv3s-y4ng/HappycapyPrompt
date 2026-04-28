---
version: alpha
name: HappycapyPrompt
description: A warm, editorial prompt library inspired by happycapy.ai

colors:
  bg: "#fcfbf8"
  surface: "#f9f6f1"
  border: "#e8e2d9"
  primary: "#2e2929"
  secondary: "#6b7280"
  accent: "#ff6b4a"
  black: "#000000"
  white: "#ffffff"

typography:
  display:
    fontFamily: "'Instrument Serif', serif"
    fontSize: "3rem"
    fontWeight: "400"
    fontStyle: "italic"
    lineHeight: "1.1"
  h1:
    fontFamily: "'Instrument Serif', serif"
    fontSize: "2.25rem"
    fontWeight: "400"
    lineHeight: "1.2"
  h2:
    fontFamily: "'Instrument Serif', serif"
    fontSize: "1.5rem"
    fontWeight: "400"
    lineHeight: "1.3"
  body:
    fontFamily: "system-ui, -apple-system, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: "400"
    lineHeight: "1.6"
  label:
    fontFamily: "system-ui, -apple-system, sans-serif"
    fontSize: "0.75rem"
    fontWeight: "500"
    letterSpacing: "0.05em"

rounded:
  sm: "8px"
  md: "12px"
  lg: "16px"
  full: "9999px"

spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "40px"

components:
  btn-primary:
    backgroundColor: "{colors.black}"
    textColor: "{colors.white}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "10px 20px"
  btn-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.primary}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "10px 20px"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.primary}"
    rounded: "{rounded.md}"
    padding: "{spacing.lg}"
  chip-active:
    backgroundColor: "{colors.black}"
    textColor: "{colors.white}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "6px 14px"
  chip-inactive:
    backgroundColor: "transparent"
    textColor: "{colors.secondary}"
    typography: "{typography.label}"
    rounded: "{rounded.full}"
    padding: "6px 14px"
  nav:
    backgroundColor: "rgba(252,251,248,0.85)"
    textColor: "{colors.primary}"
---

## Overview

HappycapyPrompt is a curated prompt library with a warm, editorial aesthetic.
Inspired by happycapy.ai — parchment backgrounds, serif headings, clean system UI for body text.
The accent orange (#ff6b4a) is used sparingly: hover states, copy-success feedback, active tags.

## Colors

Warm whites and parchment tones create a calm, focused reading environment.
The accent color is used only for interactive feedback — never decorative.
Never use pure white (#fff) as a background; always use the warm variant.

## Typography

Instrument Serif for all headings — weight 400, never bold.
Italic variant for emphasis in hero text (matching happycapy.ai hero style).
System UI for all UI chrome: labels, buttons, metadata, search.
Never mix two display fonts in the same view.

## Layout

Sticky top navbar with blur backdrop.
Category chips row pinned below navbar on scroll.
Prompt grid: 1 col mobile → 2 col tablet → 3 col desktop → 4 col wide.
Image-prompt cards show the image on top, text below.
Text-prompt cards are uniform height with content truncated at 3 lines.

## Components

**PromptCard**: Surface background, 12px radius, 1px border in border color.
Image cards show thumbnail at 16:9 ratio, clipped. No border on image.
Bottom row: category chip + copy button (ghost, turns accent on success).

**Modal**: Slides up from bottom on mobile, centered on desktop.
Backdrop: rgba(0,0,0,0.4) blur. Content area uses bg color.
Shows full prompt content in a scrollable monospace block.

**SearchBar**: Full width, surface background, border, 9999px radius.
Placeholder: "搜索 prompt…". Icon on left.

**CategoryTabs**: Horizontal scrollable row of chips.
Active chip: black fill. Inactive: ghost with secondary text.
