"""
Unified plotting style for Ping_Key paper figures.
Matches LaTeX color definitions in main.tex.
"""
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns

# ── LaTeX-matching colors (from main.tex \definecolor) ──────────────
PK_BLUE   = '#3572A5'   # pkBlue   RGB(53,114,165)
PK_TEAL   = '#35908D'   # pkTeal   RGB(53,144,141)
PK_ORANGE = '#E2843A'   # pkOrange RGB(226,132,58)
PK_GREEN  = '#58955E'   # pkGreen  RGB(88,149,94)
PK_PURPLE = '#755CA8'   # pkPurple RGB(117,92,168)
PK_GRAY   = '#7D7D7D'   # pkGray   RGB(125,125,125)

PK_LIGHT_BLUE   = '#8AB4D6'
PK_LIGHT_ORANGE = '#F0B888'
PK_LIGHT_TEAL   = '#7EC0BE'
PK_LIGHT_PURPLE = '#B0A0D0'
PK_LIGHT_GREEN  = '#A0C8A4'

# Semantic colors
PK_VALID   = PK_GREEN
PK_INVALID = PK_ORANGE
PK_ERROR   = '#C0392B'

# ── Per-experiment color assignments (consistent across all figures) ─
BASELINE_COLORS = {
    'Full-Cold': PK_BLUE,
    'LLM-Full':  PK_ORANGE,
    'LLM-Slim':  PK_TEAL,
    'LLM-Py':    PK_PURPLE,
    'TFG':       PK_GRAY,
}

ABLATION_COLORS = {
    'Full':             PK_BLUE,
    'No-Fixer':         PK_ORANGE,
    'No-Learner':       PK_TEAL,
    'No-Fixer-Learner': PK_PURPLE,
}

RUNTIME_COLORS = {
    'Full': PK_BLUE,
    'Slim': PK_ORANGE,
    'Py':   PK_TEAL,
}

LEARNER_COLORS = {
    'Cold (w/ Learner)': PK_BLUE,
    'Hot (w/ Learner)':  PK_ORANGE,
    'w/o Learner':       PK_GRAY,
}

REPEAT_COLORS = {
    'Run-0': PK_BLUE,
    'Run-1': PK_ORANGE,
    'Run-2': PK_TEAL,
}

# ── Line styles for radar charts ────────────────────────────────────
BASELINE_LINES = {
    'Full-Cold': ('-',  2.2),
    'LLM-Full':  ('--', 1.8),
    'LLM-Slim':  ('-.', 1.6),
    'LLM-Py':    (':',  1.4),
    'TFG':       ('-',  1.6),
}

ABLATION_LINES = {
    'Full':             ('-',  2.2),
    'No-Fixer':         ('--', 1.8),
    'No-Learner':       ('-.', 1.8),
    'No-Fixer-Learner': (':',  1.6),
}

RUNTIME_LINES = {
    'Full': ('-',  2.2),
    'Slim': ('--', 1.8),
    'Py':   (':',  1.6),
}

REPEAT_LINES = {
    'Run-0': ('-',  2.2),
    'Run-1': ('--', 1.8),
    'Run-2': (':',  1.6),
}

# ── Fill alphas for radar charts ────────────────────────────────────
FILL_ALPHA = 0.10

# ── Stage colors (Pipeline stages) ─────────────────────────────────
STAGE_COLORS = {
    'Extraction': PK_BLUE,
    'Generator':  PK_GREEN,
    'Fixer':      PK_ORANGE,
}

# Diagnostic type colors
DIAG_COLORS = {
    'env':    PK_BLUE,
    'script': PK_ORANGE,
    'mixed':  PK_PURPLE,
}

# Recipe source colors
RECIPE_COLORS = {
    'Memory': PK_BLUE,
    'LLM':    PK_ORANGE,
}

# ── Figure sizes (inches), tuned for twocolumn 10pt layout ──────────
COL_W = 3.45            # single column width
PAGE_W = 7.1            # full page width
FIG_SINGLE = (COL_W, 2.6)               # single-column bar chart
FIG_SINGLE_TALL = (COL_W, 3.2)          # single-column taller
FIG_WIDE = (PAGE_W, 3.0)                # full-width chart
FIG_RADAR_4 = (PAGE_W, 2.8)             # full-width 1×4 radar
FIG_RADAR_4_KT = (PAGE_W, 3.2)          # full-width 1×4 radar (key-types, more labels)

# ── Apply unified rcParams ──────────────────────────────────────────
def apply_style():
    """Set unified matplotlib rcParams for all figures."""
    matplotlib.rcParams.update({
        'font.family':      'serif',
        'font.size':        8,
        'axes.titlesize':   9,
        'axes.labelsize':   8,
        'xtick.labelsize':  7,
        'ytick.labelsize':  7,
        'legend.fontsize':  7,
        'figure.dpi':       150,
        'savefig.dpi':      300,
        'savefig.bbox':     'tight',
        'savefig.pad_inches': 0.04,
        'axes.spines.top':    False,
        'axes.spines.right':  False,
        'axes.grid':        True,
        'grid.linestyle':   '--',
        'grid.linewidth':   0.4,
        'grid.alpha':       0.5,
    })
    sns.set_theme(style='whitegrid', rc=matplotlib.rcParams)
