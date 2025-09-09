"""
Theme configuration for CPI Tracker visuals and report styling.

Provides a cohesive red/grey palette and small helpers for Plotly traces.
"""
from typing import Dict, List
import numpy as np
import pandas as pd

# Core red/grey palette
PALETTE: Dict[str, str] = {
    # neutrals / base
    "background": "#ffffff",
    "text": "#222222",
    "grid": "#e5e5e5",
    # header / accents
    "header_bg": "#8b0000",      # deep red
    "header_text": "#ffffff",
    # table accents
    "table_header_bg": "#b22222",  # firebrick
    "table_row_light": "#f7f7f7",
    "table_row_dark": "#eeeeee",
    # city colors (red/grey tones)
    "hanoi_primary": "#9e2a2b",   # oxblood red
    "hanoi_secondary": "#e76f51", # terracotta
    "hcmc_primary": "#6b705c",   # olive grey
    "hcmc_secondary": "#a5a58d", # light olive grey
}


def get_city_color(city: str, variant: str = "primary") -> str:
    key = f"{city.lower()}_{variant}"
    return PALETTE.get(key, PALETTE["text"])  # fallback to text color


def red_grey_sequential(n: int) -> List[str]:
    """Return n colors from dark→light red for positives.
    If n <= 0, returns an empty list.
    """
    reds = [
        "#7f1d1d",  # dark
        "#9f2222",
        "#b82828",
        "#cf3a3a",
        "#e25555",
        "#ef7979",  # light
    ]
    if n <= 0:
        return []
    if n <= len(reds):
        return reds[:n]
    # interpolate by repeating last
    return reds + [reds[-1]] * (n - len(reds))


def grey_sequential(n: int) -> List[str]:
    """Return n colors from dark→light grey for negatives.
    If n <= 0, returns an empty list.
    """
    greys = [
        "#3f3f3f",
        "#555555",
        "#6b6b6b",
        "#828282",
        "#a0a0a0",
        "#c2c2c2",
    ]
    if n <= 0:
        return []
    if n <= len(greys):
        return greys[:n]
    return greys + [greys[-1]] * (n - len(greys))


def colors_for_contributions(series: pd.Series) -> List[str]:
    """Map positive contributions to red tones, non-positives to grey tones.

    Returns a color list aligned with the filtered, plotted series order.
    """
    s = series.dropna()
    # keep only visible categories (filtered outside typically)
    pos_mask = s > 0
    neg_mask = ~pos_mask
    pos_count = int(pos_mask.sum())
    neg_count = int(neg_mask.sum())
    pos_colors = iter(red_grey_sequential(pos_count))
    neg_colors = iter(grey_sequential(neg_count))
    colors: List[str] = []
    for val in s.values:
        colors.append(next(pos_colors) if val > 0 else next(neg_colors))
    return colors

