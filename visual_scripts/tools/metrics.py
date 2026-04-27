"""
Shared verdict logic and metric computation for all analysis notebooks.

Verdict rules per case (unified across all experiments):
  - No records / empty credentials / details → ERROR
  - Any record is VALID → VALID
  - No VALID, but at least one INVALID or WARNING → INVALID
  - All ERROR → ERROR

Metric computation:
  - ERROR samples are **excluded** from the denominator for Acc / Prec / Rec / F1.
  - Accuracy  = (TP + TN) / eval_total        (eval_total = total − error_count)
  - Precision = TP / (TP + FP)
  - Recall    = TP / (TP + FN)
  - F1        = 2·P·R / (P + R)
  - Error Rate = error_count / total           (over all samples)
"""

from __future__ import annotations

import pandas as pd

# ═══════════════════════════════════════════════════════════════════════════
# Verdict helpers
# ═══════════════════════════════════════════════════════════════════════════

def classify_cred(vr: str) -> str:
    """Map a single credential ``verification_result`` string to VALID / INVALID / ERROR.

    ``[WARNING]`` is treated as INVALID.
    """
    if '[VALID]' in vr:
        return 'VALID'
    if '[INVALID]' in vr or '[WARNING]' in vr:
        return 'INVALID'
    return 'ERROR'


def classify_cred_raw(vr: str) -> str:
    """4-class credential classification (keeps WARNING separate from INVALID).

    Used for credential selection priority ordering.
    """
    if '[VALID]' in vr:
        return 'VALID'
    if '[INVALID]' in vr:
        return 'INVALID'
    if '[WARNING]' in vr:
        return 'WARNING'
    return 'ERROR'


_SELECT_PRIORITY = {'VALID': 0, 'INVALID': 1, 'WARNING': 2, 'ERROR': 3}


def select_credential(
    items: list[dict],
    *,
    vr_key: str = 'verification_result',
) -> tuple[int, dict | None]:
    """Select one representative credential/detail from a list.

    Priority: VALID > INVALID > WARNING > ERROR.

    Parameters
    ----------
    items : list of dicts
        Each dict should contain a field named *vr_key*.
    vr_key : str
        Key for the verification_result field.

    Returns
    -------
    (index, item) – index of the selected item and the item dict itself.
    Returns ``(-1, None)`` when *items* is empty.
    """
    if not items:
        return -1, None
    best_idx = 0
    best_pri = _SELECT_PRIORITY.get(
        classify_cred_raw(items[0].get(vr_key, '')), 3
    )
    for i, item in enumerate(items[1:], 1):
        pri = _SELECT_PRIORITY.get(
            classify_cred_raw(item.get(vr_key, '')), 3
        )
        if pri < best_pri:
            best_pri = pri
            best_idx = i
    return best_idx, items[best_idx]


def case_verdict(labels: list[str]) -> str:
    """Determine a single verdict for a case from a list of per-record labels.

    Rules:
      - Empty list → ERROR
      - Any VALID  → VALID
      - No VALID but any INVALID → INVALID
      - All ERROR  → ERROR
    """
    if not labels:
        return 'ERROR'
    if 'VALID' in labels:
        return 'VALID'
    if 'INVALID' in labels:
        return 'INVALID'
    return 'ERROR'


def sgz_verdict(credentials: list) -> str:
    """File-level verdict for CredProbe / SGZ data.

    Each credential has a ``verification_result`` field.
    """
    if not credentials:
        return 'ERROR'
    labels = [classify_cred(c.get('verification_result', '')) for c in credentials]
    return case_verdict(labels)


def llm_verdict(stdout: str) -> str:
    """Verdict from LLM-based system ``stdout`` tags."""
    if '[VALID]' in stdout:
        return 'VALID'
    if '[INVALID]' in stdout or '[NOT_FOUND]' in stdout:
        return 'INVALID'
    return 'ERROR'


def file_label(details: list) -> str:
    """Verdict from a file's ``details`` list (each detail has ``verification_result``).

    Used by ablation / learner / envmake experiments where data is in ``details``.
    """
    if not details:
        return 'ERROR'
    labels = [classify_cred(d.get('verification_result', '')) for d in details]
    return case_verdict(labels)


# ═══════════════════════════════════════════════════════════════════════════
# Metric computation
# ═══════════════════════════════════════════════════════════════════════════

def compute_metrics(
    df: pd.DataFrame,
    *,
    verdict_col: str = 'verdict',
    gt_col: str = 'ground_truth',
    pos_label: str = 'active',
    neg_label: str = 'inactive',
) -> dict:
    """Binary classification metrics. ERROR samples excluded from denominator.

    Parameters
    ----------
    df : DataFrame
        Must contain columns *verdict_col* and *gt_col*.
    verdict_col : str
        Column with VALID / INVALID / ERROR labels.
    gt_col : str
        Column with ground-truth labels (*pos_label* / *neg_label*).
    pos_label, neg_label : str
        Values that denote positive (active) and negative (inactive) ground truth.

    Returns
    -------
    dict with keys:
        accuracy, precision, recall, f1      (0–1 ratios, rounded to 4 dp)
        error_rate                           (0–1 ratio)
        total, eval_total, error_count
        tp, fp, tn, fn
        error_active, error_inactive
    """
    total = len(df)
    if total == 0:
        return dict(
            accuracy=0.0, precision=0.0, recall=0.0, f1=0.0,
            error_rate=0.0, total=0, eval_total=0, error_count=0,
            tp=0, fp=0, tn=0, fn=0,
            error_active=0, error_inactive=0,
        )

    verdicts = df[verdict_col]
    gt = df[gt_col]

    is_error = verdicts == 'ERROR'
    df_eval = df[~is_error]
    eval_total = len(df_eval)

    err_active = int((is_error & (gt == pos_label)).sum())
    err_inactive = int((is_error & (gt == neg_label)).sum())
    error_count = err_active + err_inactive

    eval_v = df_eval[verdict_col]
    eval_gt = df_eval[gt_col]

    tp = int(((eval_gt == pos_label) & (eval_v == 'VALID')).sum())
    fp = int(((eval_gt == neg_label) & (eval_v == 'VALID')).sum())
    tn = int(((eval_gt == neg_label) & (eval_v == 'INVALID')).sum())
    fn = int(((eval_gt == pos_label) & (eval_v == 'INVALID')).sum())

    accuracy = (tp + tn) / eval_total if eval_total else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    error_rate = error_count / total

    return dict(
        accuracy=round(accuracy, 4),
        precision=round(precision, 4),
        recall=round(recall, 4),
        f1=round(f1, 4),
        error_rate=round(error_rate, 4),
        total=total,
        eval_total=eval_total,
        error_count=error_count,
        tp=tp, fp=fp, tn=tn, fn=fn,
        error_active=err_active,
        error_inactive=err_inactive,
    )
