"""Chart style for the FINM Outlook report.

This module is the single source of truth for the report's chart design
language. Every figure that appears in the report should be produced with
``use_outlook_style()`` active and should draw its colors from the tokens
defined here. See ``reports/style_guide_charts.pdf`` for the full guide.

Design contract with LaTeX
--------------------------
Matplotlib renders the *plot area only*: marks, axes, tick labels, and an
in-plot legend. The chart title, subtitle, and source note are typeset by
LaTeX (see the ``outlookfigure`` environment in ``reports/finm_outlook.sty``)
so that all display typography in the PDF comes from one type system.

Palette
-------
The three categorical series colors (navy, teal, orange — always assigned in
that order, never cycled) were validated for colorblind separation, lightness,
chroma, and 3:1 contrast against a white surface. Tan is a background color
for reference bands and motifs; it is never a data series.
"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.font_manager as fm

## Categorical series colors, assigned in fixed order: first series navy,
## second teal, third orange. A fourth series should prompt a redesign
## (facet, fold into "other", or split the chart) rather than a new hue.
NAVY = "#2E5EA8"
TEAL = "#0E93A8"
ORANGE = "#C05131"
SERIES = [NAVY, TEAL, ORANGE]

## Background / accent colors. Never used for data series.
TAN = "#D9A583"  # reference bands (e.g., target ranges), motif bars
TAN_LIGHT = "#EBCDB6"  # lighter band fill when TAN is too heavy

## Ink (text) colors. Text always wears ink, never a series color.
INK = "#414042"  # headings, axis labels that need emphasis
INK_BODY = "#54585A"  # default text
INK_MUTED = "#8A8D8F"  # tick labels, de-emphasized annotations

## Chart furniture
GRID = "#D9D9D6"  # y-gridlines
BASELINE = "#B5B8B8"  # bottom spine / zero line

## TeX Live ships Source Sans as sourcesanspro (SourceSansPro-*.otf) through
## 2024 and as sourcesans (SourceSans3-*.otf) from 2025 on. The trailing "*"
## matches both directory names; reports/finm_outlook.sty makes the same
## choice on the LaTeX side, so the two stay in sync.
_FONT_DIR_PATTERNS = [
    "/usr/local/texlive/*/texmf-dist/fonts/opentype/adobe/sourcesans*",
    "/usr/share/texlive/texmf-dist/fonts/opentype/adobe/sourcesans*",
    "/usr/share/texmf/fonts/opentype/adobe/sourcesans*",
    "C:/texlive/*/texmf-dist/fonts/opentype/adobe/sourcesans*",
]


def register_source_sans():
    """Register Source Sans with matplotlib if TeX Live provides it.

    Returns the family name to use: whatever the installed Regular face
    calls itself ("Source Sans Pro" or "Source Sans 3"), read off the font
    file rather than hardcoded so a TeX Live upgrade cannot silently drop
    the charts to a different typeface. Falls back to matplotlib's default
    sans-serif on machines without the font.
    """
    import glob

    families = {}
    for pattern in _FONT_DIR_PATTERNS:
        for fontdir in glob.glob(pattern):
            for otf in Path(fontdir).glob("*.otf"):
                fm.fontManager.addfont(str(otf))
                if otf.stem.endswith("-Regular"):
                    families[otf.stem] = fm.FontProperties(fname=str(otf)).get_name()
    ## Prefer Source Sans 3 when both packages are installed, matching the
    ## order finm_outlook.sty tests them in.
    for stem in ("SourceSans3-Regular", "SourceSansPro-Regular"):
        if stem in families:
            return families[stem]
    return "DejaVu Sans"


def use_outlook_style():
    """Apply the report's matplotlib style globally.

    Call once at the top of a chart script, after imports and before any
    plotting. Layout rules: horizontal gridlines only, no top/right/left
    spines, frameless legend, and a light baseline. Figures are saved at
    300 dpi; the standard figure size is 8 x 4.5 inches (a 16:9 plot that
    spans the report's text width).
    """
    family = register_source_sans()
    mpl.rcParams.update(
        {
            "figure.figsize": (8, 4.5),
            "figure.facecolor": "white",
            "figure.dpi": 100,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "savefig.facecolor": "white",
            "font.family": family,
            "font.size": 11,
            "text.color": INK_BODY,
            "axes.facecolor": "white",
            "axes.edgecolor": BASELINE,
            "axes.labelcolor": INK_BODY,
            "axes.titlesize": 11,
            "axes.labelsize": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "grid.color": GRID,
            "grid.linewidth": 0.8,
            "axes.axisbelow": True,
            "axes.prop_cycle": mpl.cycler(color=SERIES),
            "xtick.color": INK_MUTED,
            "ytick.color": INK_MUTED,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "xtick.direction": "out",
            "ytick.left": False,
            "lines.linewidth": 2.0,
            "lines.solid_capstyle": "round",
            "legend.frameon": False,
            "legend.fontsize": 10.5,
            "legend.handlelength": 1.4,
        }
    )


def year_axis(ax, base=2):
    """Compact year ticks in the report style: '18, '20, '22, ..."""
    import matplotlib.dates as mdates

    ax.xaxis.set_major_locator(mdates.YearLocator(base=base))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("'%y"))
    ax.margins(x=0.01)
    return ax


def percent_axis(ax, decimals=0):
    """Format the y-axis tick labels as percentages (e.g., ``4%``)."""
    from matplotlib.ticker import FuncFormatter

    fmt = f"{{x:.{decimals}f}}%"
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: fmt.format(x=x)))
    return ax


def dollars_axis(ax, unit="T", decimals=0):
    """Format the y-axis tick labels as dollar amounts (e.g., ``$4T``)."""
    from matplotlib.ticker import FuncFormatter

    fmt = f"${{x:,.{decimals}f}}{unit}"
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: fmt.format(x=x)))
    return ax


def end_label(ax, x, y, text, color=INK_BODY, dx=6):
    """Direct-label a line at its right end, in ink (never series color)."""
    ax.annotate(
        text,
        xy=(x, y),
        xytext=(dx, 0),
        textcoords="offset points",
        va="center",
        ha="left",
        fontsize=10.5,
        color=color,
    )
