"""Chỉ số dùng chung cho compare_eval.py và eval_test.py (không đọc ảnh).

Điểm từ chối (cao = tin là trong phạm vi):
  msp    = max softmax(logits / T)
  energy = logsumexp(logits)  (= −năng lượng với nhiệt độ 1; Liu et al. 2020)
  margin = p1 − p2 của softmax(logits / T)
"""
from collections import defaultdict

import numpy as np


def softmax(z):
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


def scores(logits, T=1.0):
    p = softmax(logits / T)
    ps = np.sort(p, 1)
    m = logits.max(1, keepdims=True)
    lse = (m + np.log(np.exp(logits - m).sum(1, keepdims=True)))[:, 0]
    return {"msp": ps[:, -1], "energy": lse, "margin": ps[:, -1] - ps[:, -2]}


def cls_metrics(logits, y, K):
    from sklearn.metrics import f1_score
    if len(y) == 0:
        return {"n": 0, "top1": None, "top3": None, "macro_f1": None}
    pred = logits.argmax(1)
    top3 = np.argsort(-logits, 1)[:, :3]
    present = sorted(set(y.tolist()))
    return {"n": int(len(y)), "top1": float((pred == y).mean()), "top3": float((top3 == y[:, None]).any(1).mean()),
            # macro-F1 trên các lớp có mặt trong tập (tránh lớp n = 0 kéo xuống 0)
            "macro_f1": float(f1_score(y, pred, average="macro", labels=present, zero_division=0))}


def confusion(y, pred, K):
    cm = np.zeros((K, K), dtype=int)
    np.add.at(cm, (y, pred), 1)
    return cm


def confusable_groups(classes):
    """classes: list (class_id, ten_viet, cap_de_nham) -> {tên nhóm: [chỉ số lớp]}."""
    groups = defaultdict(list)
    for i, (_, _, cap) in enumerate(classes):
        for g in filter(None, (cap or "").split("|")):
            groups[g.strip()].append(i)
    return dict(sorted(groups.items()))


def confusable_summary(cm, classes):
    """-> {nhóm: {"n", "nham_trong_nhom", "ti_le"}} (quy tắc 11)."""
    out = {}
    for g, idx in confusable_groups(classes).items():
        tot = sum(int(cm[i].sum()) for i in idx)
        within = sum(int(cm[i, j]) for i in idx for j in idx if i != j)
        out[g] = {"n": tot, "nham_trong_nhom": within, "ti_le": within / tot if tot else None}
    return out


def confusable_md(cm, classes, title):
    names = [c[1] for c in classes]
    L = [f"## {title}", "", "Hàng = nhãn thật, cột = dự đoán trong nhóm + 'khác'. Chỉ số đo được.", ""]
    for g, idx in confusable_groups(classes).items():
        tot = sum(int(cm[i].sum()) for i in idx)
        within = sum(int(cm[i, j]) for i in idx for j in idx if i != j)
        L += [f"### {g}", "", "| thật \\ dự đoán | " + " | ".join(names[j] for j in idx) + " | khác | n |",
              "|---|" + "---|" * (len(idx) + 2)]
        for i in idx:
            other = int(cm[i].sum()) - sum(int(cm[i, j]) for j in idx)
            L.append(f"| {names[i]} | " + " | ".join(str(cm[i, j]) for j in idx) + f" | {other} | {int(cm[i].sum())} |")
        L += ["", f"Tỉ lệ nhầm trong nhóm: {within}/{tot} = {within / tot:.2%}" if tot else "Không có ảnh.", ""]
    return L
