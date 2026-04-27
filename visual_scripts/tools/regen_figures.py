#!/usr/bin/env python3
"""
Regenerate ALL paper figures with unified styling.
Reads pre-processed JSON metrics from visual/*/output/ and writes PDFs to assets/.
"""
import json, pathlib, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')          # non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D

# Add tools/ to path so we can import plot_style
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import plot_style as S

S.apply_style()

ROOT    = pathlib.Path(__file__).resolve().parent.parent
VIS     = ROOT / 'visual'
ASSETS  = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)

# ── Load all pre-processed JSON data ────────────────────────────────
def load_json(path):
    with open(path) as f:
        return json.load(f)

baseline_data  = load_json(VIS / '_1baseline/output/baseline_metrics.json')
ablation_data  = load_json(VIS / '_2abl/output/ablation_metrics.json')
generator_data = load_json(VIS / '_3genenator/output/generator_analysis.json')
fixer_data     = load_json(VIS / '_4fixer/output/fixer_analysis.json')
learner_data   = load_json(VIS / '_5learner/output/learner_analysis.json')
repeat_data    = load_json(VIS / '_choose_full/output/repeat_metrics.json')

# ── Shared constants ────────────────────────────────────────────────
METRICS      = ['accuracy', 'precision', 'recall', 'f1']
METRIC_LABELS = ['Accuracy', 'Precision', 'Recall', 'F1']
MODALITIES   = ['audio', 'code', 'image', 'pdf', 'ppt', 'video', 'word']
MOD_LABELS   = [m.upper() if m in ('pdf','ppt') else m.capitalize() for m in MODALITIES]

# Discover key types from baseline data
_sample_sys = list(baseline_data.keys())[0]
ALL_KEY_TYPES = sorted(baseline_data[_sample_sys]['by_keytype'].keys())
KT_LABELS = [k.replace('_', ' ').title() for k in ALL_KEY_TYPES]

BASELINE_SYSTEMS = ['Full-Cold', 'LLM-Full', 'LLM-Slim', 'LLM-Py', 'TFG']

def save(fig, name):
    """Save figure to assets/ as PDF."""
    fig.savefig(ASSETS / f'{name}.pdf')
    plt.close(fig)
    print(f'  ✓ {name}.pdf')

# ── Helper: draw grouped bar chart ──────────────────────────────────
def grouped_bar(ax, categories, groups, values_dict, colors, cat_labels=None,
                ylabel='Score (%)', ylim_top=110, show_values=True, fontsize_val=5.5):
    """Draw a grouped bar chart.
    groups: list of group names  (e.g. system names)
    categories: list of category names  (e.g. metric names)
    values_dict: {group: [val_per_category]}
    """
    x = np.arange(len(categories))
    n = len(groups)
    total_w = min(0.82, 0.18 * n)
    w = total_w / n
    for i, g in enumerate(groups):
        offset = x + (i - (n - 1) / 2) * w
        vals = values_dict[g]
        bars = ax.bar(offset, vals, w * 0.92, color=colors[g],
                       edgecolor='white', linewidth=0.4, label=g, zorder=3)
        if show_values:
            for bar, v in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
                        f'{v:.1f}', ha='center', va='bottom', fontsize=fontsize_val)
    ax.set_xticks(x)
    ax.set_xticklabels(cat_labels or categories)
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, ylim_top)
    ax.set_axisbelow(True)

# ── Helper: draw 1×4 radar chart ───────────────────────────────────
def radar_1x4(experiments, metrics_by_exp, dimensions, dim_labels,
              colors, line_styles, figsize, title_prefix='',
              label_fontsize=7.5):
    """Return fig with 1×4 polar subplots (one per metric)."""
    N = len(dimensions)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles_c = angles + angles[:1]

    fig, axes = plt.subplots(1, 4, figsize=figsize, subplot_kw=dict(polar=True))

    for ax_idx, (metric, mtitle) in enumerate(zip(METRICS, METRIC_LABELS)):
        ax = axes[ax_idx]
        # Grid rings
        for rv in [20, 40, 60, 80, 100]:
            ax.plot(angles_c, [rv] * (N + 1), color='#999999',
                    linewidth=0.35, linestyle='--', zorder=1)
            if rv < 100:
                ax.text(angles[0], rv + 2, f'{rv}', ha='center', va='bottom',
                        fontsize=5, color='#666666')
        # Spoke lines
        for ang in angles:
            ax.plot([ang, ang], [0, 100], color='#bbbbbb', linewidth=0.35, zorder=1)

        ax.set_xticks(angles)
        ax.set_xticklabels(dim_labels, fontsize=label_fontsize, color='black')
        ax.set_yticks([])
        ax.set_ylim(0, 105)
        ax.set_facecolor('#f5f5f5')
        ax.spines['polar'].set_visible(True)
        ax.spines['polar'].set_color('#999999')
        ax.spines['polar'].set_linewidth(0.8)

        for exp in experiments:
            vals = []
            by_dim = metrics_by_exp[exp]
            for d in dimensions:
                v = by_dim.get(d, {}).get(metric, 0)
                if v <= 1.0 and metric != 'error_rate':
                    v *= 100
                vals.append(v)
            vals_c = vals + vals[:1]
            c = colors[exp]
            ls, lw = line_styles[exp]
            ax.fill(angles_c, vals_c, color=c, alpha=S.FILL_ALPHA, zorder=2)
            ax.plot(angles_c, vals_c, color=c, linewidth=lw, linestyle=ls, zorder=3)
            ax.scatter(angles, vals, s=10, color=c, zorder=4, linewidths=0)

        ax.set_title(mtitle, fontweight='bold', pad=12, fontsize=8)

    # Shared legend
    handles = [Line2D([0], [0], color=colors[s], linewidth=line_styles[s][1],
                      linestyle=line_styles[s][0], label=s) for s in experiments]
    fig.legend(handles=handles, ncol=len(experiments),
               loc='lower center', bbox_to_anchor=(0.5, -0.04),
               frameon=True, framealpha=0.95, edgecolor='#cccccc',
               fontsize=6.5, columnspacing=1.0, handlelength=1.8)
    fig.subplots_adjust(bottom=0.14, wspace=0.35)
    return fig


# =====================================================================
# 1. BASELINE FIGURES
# =====================================================================
print('\n── Baseline figures ──')

# 1a. Overall bar chart
fig, ax = plt.subplots(figsize=S.FIG_SINGLE_TALL)
vals_dict = {}
for sys in BASELINE_SYSTEMS:
    vals_dict[sys] = [baseline_data[sys]['overall'][m] * 100 for m in METRICS]
grouped_bar(ax, METRICS, BASELINE_SYSTEMS, vals_dict, S.BASELINE_COLORS,
            cat_labels=METRIC_LABELS, ylim_top=115)
ax.legend(ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.12),
          frameon=True, framealpha=0.95, edgecolor='#cccccc',
          columnspacing=0.6, handlelength=1.2, fontsize=6)
fig.subplots_adjust(bottom=0.22)
save(fig, 'baseline_overall_bar')

# 1b. Modality radar
by_mod = {sys: baseline_data[sys]['by_modality'] for sys in BASELINE_SYSTEMS}
fig = radar_1x4(BASELINE_SYSTEMS, by_mod, MODALITIES, MOD_LABELS,
                S.BASELINE_COLORS, S.BASELINE_LINES, S.FIG_RADAR_4)
save(fig, 'baseline_modality_radar')

# 1c. Key-type radar
by_kt = {sys: baseline_data[sys]['by_keytype'] for sys in BASELINE_SYSTEMS}
fig = radar_1x4(BASELINE_SYSTEMS, by_kt, ALL_KEY_TYPES, KT_LABELS,
                S.BASELINE_COLORS, S.BASELINE_LINES, S.FIG_RADAR_4_KT,
                label_fontsize=5.5)
save(fig, 'baseline_keytype_radar')


# =====================================================================
# 2. ABLATION FIGURES
# =====================================================================
print('\n── Ablation figures ──')

ABL_EXPS = ['Full', 'No-Fixer', 'No-Learner', 'No-Fixer-Learner']

# 2a. Overall ablation metrics (two subplots: classification + error rate)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(S.COL_W, 2.8),
                                gridspec_kw={'width_ratios': [3, 1.2]})
vals_dict = {}
for exp in ABL_EXPS:
    vals_dict[exp] = [ablation_data['overall_metrics'][exp][m] for m in METRICS]
grouped_bar(ax1, METRICS, ABL_EXPS, vals_dict, S.ABLATION_COLORS,
            cat_labels=METRIC_LABELS, ylim_top=109, fontsize_val=4.5)
ax1.legend(ncol=2, loc='lower center', bbox_to_anchor=(0.5, -0.30),
           frameon=True, edgecolor='#cccccc', fontsize=5, columnspacing=0.4)
ax1.set_title('Classification Metrics', fontsize=7, pad=4)

x2 = np.arange(1)
n = len(ABL_EXPS)
w = 0.18
for i, exp in enumerate(ABL_EXPS):
    v = ablation_data['overall_metrics'][exp]['error_rate']
    ax2.bar(x2 + (i - (n-1)/2) * w, [v], w, color=S.ABLATION_COLORS[exp],
            edgecolor='white', linewidth=0.4, zorder=3)
    ax2.text(x2[0] + (i - (n-1)/2) * w, v + 0.2, f'{v:.1f}%',
             ha='center', va='bottom', fontsize=4.5)
ax2.set_xticks(x2)
ax2.set_xticklabels(['Error Rate'], fontsize=7)
ax2.set_ylabel('Rate (%)')
ax2.set_title('Error Rate', fontsize=7, pad=4)
max_err = max(ablation_data['overall_metrics'][e]['error_rate'] for e in ABL_EXPS)
ax2.set_ylim(0, max_err * 1.5)
ax2.set_axisbelow(True)
fig.subplots_adjust(bottom=0.28, wspace=0.4)
save(fig, 'abl_overall_metrics')

# 2b. Token consumption (stacked bar)
fig, ax = plt.subplots(figsize=S.FIG_SINGLE)
stage_keys = ['extraction_tokens', 'generator_tokens', 'fixer_tokens']
stage_labels_list = ['Extraction', 'Generator', 'Fixer']
stage_colors_list = [S.STAGE_COLORS['Extraction'], S.STAGE_COLORS['Generator'], S.STAGE_COLORS['Fixer']]
x = np.arange(len(ABL_EXPS))
bottoms = np.zeros(len(ABL_EXPS))
for sk, sl, sc in zip(stage_keys, stage_labels_list, stage_colors_list):
    vals = [ablation_data['token_stats'][exp][sk] for exp in ABL_EXPS]
    ax.bar(x, vals, 0.45, bottom=bottoms, label=sl, color=sc,
           edgecolor='white', linewidth=0.4, zorder=3)
    for j, (v, b) in enumerate(zip(vals, bottoms)):
        if v > 0:
            ax.text(x[j], b + v / 2, f'{v/1000:.0f}k', ha='center', va='center',
                    fontsize=5, color='white', fontweight='bold')
    bottoms += np.array(vals)
for j in range(len(ABL_EXPS)):
    ax.text(x[j], bottoms[j] + bottoms.max() * 0.01, f'{bottoms[j]/1000:.0f}k',
            ha='center', va='bottom', fontsize=5, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(ABL_EXPS, fontsize=6)
ax.set_ylabel('Total Tokens')
ax.legend(loc='upper right', fontsize=6, framealpha=0.9)
ax.set_axisbelow(True)
save(fig, 'abl_token_consumption')

# 2c. Modality radar
by_mod_abl = {exp: ablation_data['by_modality'][exp] for exp in ABL_EXPS}
fig = radar_1x4(ABL_EXPS, by_mod_abl, MODALITIES, MOD_LABELS,
                S.ABLATION_COLORS, S.ABLATION_LINES, S.FIG_RADAR_4)
save(fig, 'abl_modality_radar')


# =====================================================================
# 3. GENERATOR / RUNTIME FIGURES
# =====================================================================
print('\n── Generator/Runtime figures ──')

RUNTIME_EXPS = ['Full', 'Slim', 'Py']

# 3a. Generator outcome distribution (stacked bars by runtime)
# Shows: Gen→Direct Valid, Fixer→Fixed, Fixer→Failed, Gen→Direct Fail
fig, ax = plt.subplots(figsize=S.FIG_SINGLE)
outcome_order = ['Gen Direct Valid', 'Fixer Fixed', 'Fixer Failed', 'Gen Direct Fail']
outcome_fields = ['gen_direct_valid', 'fixer_fixed', 'fixer_failed', 'gen_direct_fail']
outcome_colors = [S.PK_GREEN, S.PK_BLUE, S.PK_ORANGE, S.PK_GRAY]
x = np.arange(len(RUNTIME_EXPS))
bottoms = np.zeros(len(RUNTIME_EXPS))
for label, field, color in zip(outcome_order, outcome_fields, outcome_colors):
    vals = [generator_data['generator_stats'][exp].get(field, 0) for exp in RUNTIME_EXPS]
    ax.bar(x, vals, 0.5, bottom=bottoms, label=label, color=color,
           edgecolor='white', linewidth=0.4, zorder=3)
    for j, (v, b) in enumerate(zip(vals, bottoms)):
        if v > 5:
            ax.text(x[j], b + v / 2, str(int(v)), ha='center', va='center',
                    fontsize=5.5, fontweight='bold', color='white')
    bottoms += np.array(vals, dtype=float)
ax.set_xticks(x)
ax.set_xticklabels(RUNTIME_EXPS)
ax.set_ylabel('Credential Count')
ax.legend(loc='upper right', fontsize=5.5, framealpha=0.9)
ax.set_axisbelow(True)
save(fig, 'gen_outcome')

# 3b. Final verdict distribution (grouped bar per runtime: Active/Inactive/Error)
fig, ax = plt.subplots(figsize=S.FIG_SINGLE)
verdict_labels_list = ['Active (TP)', 'Inactive (TN)', 'Missed (FN)', 'Error']
verdict_fields = ['tp', 'tn', 'fn', 'error_count']
verdict_colors = [S.PK_GREEN, S.PK_BLUE, S.PK_ORANGE, S.PK_ERROR]
x = np.arange(len(RUNTIME_EXPS))
n_v = len(verdict_labels_list)
w = 0.20
for i, (vl, vf, vc) in enumerate(zip(verdict_labels_list, verdict_fields, verdict_colors)):
    vals = [generator_data['overall_metrics'][exp].get(vf, 0) for exp in RUNTIME_EXPS]
    bars = ax.bar(x + (i - (n_v-1)/2) * w, vals, w * 0.9, color=vc,
                  edgecolor='white', linewidth=0.4, label=vl, zorder=3)
    for bar, v in zip(bars, vals):
        if v > 0:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                    str(int(v)), ha='center', va='bottom', fontsize=5)
ax.set_xticks(x)
ax.set_xticklabels(RUNTIME_EXPS)
ax.set_ylabel('Count')
ax.legend(fontsize=5.5, framealpha=0.9, ncol=2)
ax.set_axisbelow(True)
save(fig, 'gen_verdict_distribution')

# 3c. Fixer diagnosis types (stacked bar: env vs script)
# Diagnostic data is in generator_data['fixer_stats']
fig, ax = plt.subplots(figsize=S.FIG_SINGLE)
diag_types = ['env', 'script']
diag_labels = ['Environment', 'Script']
diag_colors = [S.DIAG_COLORS['env'], S.DIAG_COLORS['script']]
x = np.arange(len(RUNTIME_EXPS))
bottoms = np.zeros(len(RUNTIME_EXPS))
for dt, dl, dc in zip(diag_types, diag_labels, diag_colors):
    vals = [generator_data['fixer_stats'][exp].get(f'diag_{dt}', 0) for exp in RUNTIME_EXPS]
    ax.bar(x, vals, 0.5, bottom=bottoms, label=dl, color=dc,
           edgecolor='white', linewidth=0.4, zorder=3)
    for j, (v, b) in enumerate(zip(vals, bottoms)):
        if v > 0:
            ax.text(x[j], b + v / 2, str(int(v)), ha='center', va='center',
                    fontsize=5.5, fontweight='bold', color='white')
    bottoms += np.array(vals, dtype=float)
for j in range(len(RUNTIME_EXPS)):
    ax.text(x[j], bottoms[j] + 0.5, str(int(bottoms[j])),
            ha='center', va='bottom', fontsize=5.5, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(RUNTIME_EXPS)
ax.set_ylabel('Fix Attempts')
ax.legend(fontsize=6, framealpha=0.9)
ax.set_axisbelow(True)
save(fig, 'gen_fixer_diag_types')

# 3d. Fixer intervention by modality (grouped bar)
fig, ax = plt.subplots(figsize=S.FIG_SINGLE_TALL)
x = np.arange(len(MODALITIES))
n = len(RUNTIME_EXPS)
w = 0.25
for i, exp in enumerate(RUNTIME_EXPS):
    vals = []
    by_mod = fixer_data['by_modality'][exp]
    for mod in MODALITIES:
        v = by_mod.get(mod, {})
        vals.append(v.get('need_fix', v.get('fix_count', v.get('total_fixes', 0))))
    bars = ax.bar(x + (i - (n-1)/2) * w, vals, w * 0.9, color=S.RUNTIME_COLORS[exp],
                  edgecolor='white', linewidth=0.4, label=exp, zorder=3)
    for bar, v in zip(bars, vals):
        if v > 0:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                    str(int(v)), ha='center', va='bottom', fontsize=5)
ax.set_xticks(x)
ax.set_xticklabels(MOD_LABELS, fontsize=6.5)
ax.set_ylabel('Fixer Interventions')
ax.legend(fontsize=6, framealpha=0.9)
ax.set_axisbelow(True)
save(fig, 'gen_fixer_by_modality')

# 3e. Fixer heatmap by key type and runtime
fig, ax = plt.subplots(figsize=(S.COL_W, 3.5))
import matplotlib.colors as mcolors
heatmap_data = []
for exp in RUNTIME_EXPS:
    row = []
    by_kt = fixer_data['by_keytype'][exp]
    for kt in ALL_KEY_TYPES:
        v = by_kt.get(kt, {})
        row.append(v.get('need_fix', v.get('fix_count', v.get('total_fixes', 0))))
    heatmap_data.append(row)
hm = np.array(heatmap_data, dtype=float)
cmap = mcolors.LinearSegmentedColormap.from_list('pk', ['#ffffff', S.PK_BLUE])
im = ax.imshow(hm, cmap=cmap, aspect='auto', interpolation='nearest')
ax.set_xticks(range(len(ALL_KEY_TYPES)))
ax.set_xticklabels(KT_LABELS, rotation=55, ha='right', fontsize=5)
ax.set_yticks(range(len(RUNTIME_EXPS)))
ax.set_yticklabels(RUNTIME_EXPS, fontsize=7)
for i in range(len(RUNTIME_EXPS)):
    for j in range(len(ALL_KEY_TYPES)):
        v = int(hm[i, j])
        if v > 0:
            txt_color = 'white' if v > hm.max() * 0.5 else 'black'
            ax.text(j, i, str(v), ha='center', va='center', fontsize=5, color=txt_color)
fig.colorbar(im, ax=ax, shrink=0.7, pad=0.02)
fig.subplots_adjust(bottom=0.28)
save(fig, 'gen_fixer_heatmap_keytype')


# =====================================================================
# 4. LEARNER FIGURES
# =====================================================================
print('\n── Learner figures ──')

LEARNER_EXPS = ['Cold (w/ Learner)', 'Hot (w/ Learner)', 'w/o Learner']

# 4a. Token breakdown by stage (stacked bar)
# Learner data uses tok_extraction, tok_generator, tok_fixer
learner_stage_keys = ['tok_extraction', 'tok_generator', 'tok_fixer']
fig, ax = plt.subplots(figsize=S.FIG_SINGLE)
x = np.arange(len(LEARNER_EXPS))
bottoms = np.zeros(len(LEARNER_EXPS))
for sk, sl, sc in zip(learner_stage_keys, stage_labels_list, stage_colors_list):
    vals = [learner_data['token_stats'][exp].get(sk, 0) for exp in LEARNER_EXPS]
    ax.bar(x, vals, 0.45, bottom=bottoms, label=sl, color=sc,
           edgecolor='white', linewidth=0.4, zorder=3)
    for j, (v, b) in enumerate(zip(vals, bottoms)):
        if v > 0:
            ax.text(x[j], b + v / 2, f'{v/1000:.0f}k', ha='center', va='center',
                    fontsize=5, color='white', fontweight='bold')
    bottoms += np.array(vals, dtype=float)
for j in range(len(LEARNER_EXPS)):
    ax.text(x[j], bottoms[j] + bottoms.max() * 0.01, f'{bottoms[j]/1000:.0f}k',
            ha='center', va='bottom', fontsize=5, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(['Cold', 'Hot', 'w/o'], fontsize=6.5)
ax.set_ylabel('Total Tokens')
ax.legend(loc='upper right', fontsize=6, framealpha=0.9)
ax.set_axisbelow(True)
save(fig, 'learner_token_breakdown')

# 4b. Recipe source by modality (stacked bar)
fig, ax = plt.subplots(figsize=S.FIG_SINGLE_TALL)
# Only plot Cold and Hot (w/o Learner has no recipe data)
recipe_exps = ['Cold (w/ Learner)', 'Hot (w/ Learner)']
recipe_data_all = learner_data.get('recipe_by_modality', {})

if recipe_data_all:
    n_re = len(recipe_exps)
    x = np.arange(len(MODALITIES))
    w_tot = 0.7
    w = w_tot / n_re
    for idx_e, exp in enumerate(recipe_exps):
        mem_vals, llm_vals = [], []
        for mod in MODALITIES:
            rmod = recipe_data_all.get(exp, {}).get(mod, {})
            mem_vals.append(rmod.get('memory', rmod.get('Memory', 0)))
            llm_vals.append(rmod.get('llm', rmod.get('LLM', 0)))
        offset = x + (idx_e - (n_re - 1) / 2) * w
        ax.bar(offset, mem_vals, w * 0.9, label=f'{exp.split("(")[0].strip()} Memory',
               color=S.RECIPE_COLORS['Memory'] if idx_e == 0 else S.PK_LIGHT_BLUE,
               edgecolor='white', linewidth=0.4, zorder=3)
        ax.bar(offset, llm_vals, w * 0.9, bottom=mem_vals,
               label=f'{exp.split("(")[0].strip()} LLM',
               color=S.RECIPE_COLORS['LLM'] if idx_e == 0 else S.PK_LIGHT_ORANGE,
               edgecolor='white', linewidth=0.4, zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels(MOD_LABELS, fontsize=6.5)
    ax.set_ylabel('Credential Count')
    ax.legend(fontsize=5.5, framealpha=0.9, ncol=2)
    ax.set_axisbelow(True)
save(fig, 'learner_recipe_source')

# 4c. Cost reduction factor (grouped bar)
fig, ax = plt.subplots(figsize=S.FIG_SINGLE)
# Compute reduction factors: w/o Learner / Cold
ts_cold = learner_data['token_stats'].get('Cold (w/ Learner)', {})
ts_wo   = learner_data['token_stats'].get('w/o Learner', {})
reduction_dims = ['generator_tokens', 'fixer_tokens', 'total_tokens']
reduction_labels = ['Generator\nTokens', 'Fixer\nTokens', 'Total\nTokens']
# Also add fix attempts if available
om_cold = learner_data['overall_metrics'].get('Cold (w/ Learner)', {})
om_wo   = learner_data['overall_metrics'].get('w/o Learner', {})

reduction_vals = []
for dim in reduction_dims:
    v_cold = ts_cold.get(dim, 1)
    v_wo   = ts_wo.get(dim, 1)
    if v_cold > 0:
        reduction_vals.append(v_wo / v_cold)
    else:
        reduction_vals.append(1.0)

x = np.arange(len(reduction_dims))
bars = ax.bar(x, reduction_vals, 0.5, color=S.PK_BLUE,
              edgecolor='white', linewidth=0.4, zorder=3)
for bar, v in zip(bars, reduction_vals):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05,
            f'{v:.1f}×', ha='center', va='bottom', fontsize=6.5, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(reduction_labels, fontsize=6.5)
ax.set_ylabel('Reduction Factor (×)')
ax.axhline(y=1, color='#999999', linewidth=0.6, linestyle='--', zorder=1)
ax.set_axisbelow(True)
save(fig, 'learner_reduction_factor')


# =====================================================================
# 5. REPEAT / STABILITY FIGURES
# =====================================================================
print('\n── Repeat/Stability figures ──')

REPEAT_RUNS = ['Run-0', 'Run-1', 'Run-2']

# 5a. Overall metrics across 3 runs (grouped bar)
fig, ax = plt.subplots(figsize=S.FIG_SINGLE_TALL)
vals_dict = {}
for run in REPEAT_RUNS:
    vals_dict[run] = [repeat_data[run]['overall'][m] * 100 for m in METRICS]
grouped_bar(ax, METRICS, REPEAT_RUNS, vals_dict, S.REPEAT_COLORS,
            cat_labels=METRIC_LABELS, ylim_top=110)
ax.legend(ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.12),
          frameon=True, edgecolor='#cccccc', fontsize=6)
fig.subplots_adjust(bottom=0.2)
save(fig, 'repeat_overall_metrics')

# 5b. Per-modality F1 across 3 runs (grouped bar)
fig, ax = plt.subplots(figsize=(S.COL_W, 3.0))
x = np.arange(len(MODALITIES))
n = len(REPEAT_RUNS)
w = 0.25
for i, run in enumerate(REPEAT_RUNS):
    vals = [repeat_data[run]['by_modality'].get(mod, {}).get('f1', 0) * 100
            for mod in MODALITIES]
    bars = ax.bar(x + (i - (n-1)/2) * w, vals, w * 0.9,
                  color=S.REPEAT_COLORS[run], edgecolor='white', linewidth=0.4,
                  label=run, zorder=3)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                f'{v:.0f}', ha='center', va='bottom', fontsize=4.5)
ax.set_xticks(x)
ax.set_xticklabels(MOD_LABELS, fontsize=6.5)
ax.set_ylabel('F1 (%)')
ax.set_ylim(0, 115)
ax.legend(ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.12),
          frameon=True, edgecolor='#cccccc', fontsize=6)
ax.set_axisbelow(True)
fig.subplots_adjust(bottom=0.2)
save(fig, 'repeat_modality_metrics')


# =====================================================================
# Done
# =====================================================================
print('\n✅ All figures regenerated with unified style.')
