"""Contrast regression checks for the semantic light/dark CSS tokens."""

from pathlib import Path
import re

import pytest

CSS = (Path(__file__).resolve().parents[1] / "app/static/css/style.css").read_text()
BLOCKS = re.findall(r":root\s*\{([^}]+)\}", CSS)
THEMES = [dict(re.findall(r"(--[\w-]+):\s*(#[0-9a-fA-F]{6})", block)) for block in BLOCKS[:1]]


def luminance(color):
    values = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]
    return sum(v * weight for v, weight in zip(linear, (.2126, .7152, .0722), strict=True))


def ratio(first, second):
    light, dark = sorted((luminance(first), luminance(second)), reverse=True)
    return (light + .05) / (dark + .05)


@pytest.mark.parametrize("theme", THEMES, ids=["light"])
@pytest.mark.parametrize("foreground,background,minimum", [
    ("--text", "--surface", 4.5), ("--muted", "--surface", 4.5),
    ("--text", "--background", 4.5), ("--muted", "--background", 4.5),
    ("--accent", "--surface", 4.5), ("--accent", "--background", 4.5),
    ("--surface", "--accent", 4.5), ("--surface", "--accent-hover", 4.5),
    ("--text", "--accent-soft", 4.5), ("--accent", "--accent-soft", 4.5),
    ("--positive", "--surface", 4.5), ("--negative", "--surface", 4.5),
    ("--caution", "--surface", 4.5), ("--control-border", "--surface", 3),
])
def test_wcag_aa_theme_contrast(theme, foreground, background, minimum):
    assert ratio(theme[foreground], theme[background]) >= minimum


def test_app_is_light_only():
    assert "prefers-color-scheme" not in CSS
    assert "color-scheme: light;" in CSS
    base = (Path(__file__).resolve().parents[1] / "app/templates/base.html").read_text()
    assert '<meta name="color-scheme" content="light">' in base
