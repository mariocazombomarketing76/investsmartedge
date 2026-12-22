"""Chart generator for articles. Spec file: agent/content/figures/<slug>.json = list of figure specs.
Spec: {"type":"line|bar|stacked","title":..., "x":[...], "series":[{"name":..,"values":[..]}],
       "xlabel":"", "ylabel":"", "yfmt":"$|%|", "note":"", "alt":"(>=20 chars, describes what the chart shows)", "caption":".."}
Image is saved as 1100x600 PNG."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

COLORS = ["#0b6b4f", "#2563eb", "#f59e0b", "#7c3aed", "#dc2626", "#0891b2"]
W, H, DPI = 1100, 600, 100


def _fmt(kind):
    if kind == "$":
        return FuncFormatter(lambda v, _: f"${v:,.0f}")
    if kind == "%":
        return FuncFormatter(lambda v, _: f"{v:g}%")
    return FuncFormatter(lambda v, _: f"{v:,.0f}")


def render(spec, out):
    fig, ax = plt.subplots(figsize=(W / DPI, H / DPI), dpi=DPI)
    fig.patch.set_facecolor("white")
    x = spec["x"]; kind = spec.get("type", "line")
    if kind == "line":
        for i, s in enumerate(spec["series"]):
            ax.plot(x, s["values"], color=COLORS[i % 6], linewidth=3, label=s["name"], marker="o" if len(x) <= 12 else None)
    elif kind == "bar":
        n = len(spec["series"]); w = 0.8 / n
        for i, s in enumerate(spec["series"]):
            ax.bar([j + i * w - 0.4 + w / 2 for j in range(len(x))], s["values"], w, color=COLORS[i % 6], label=s["name"])
        ax.set_xticks(range(len(x))); ax.set_xticklabels(x)
    elif kind == "stacked":
        bottom = [0] * len(x)
        for i, s in enumerate(spec["series"]):
            ax.bar(range(len(x)), s["values"], 0.6, bottom=bottom, color=COLORS[i % 6], label=s["name"])
            bottom = [b + v for b, v in zip(bottom, s["values"])]
        ax.set_xticks(range(len(x))); ax.set_xticklabels(x)
        ax.set_ylim(top=max(bottom) * 1.2)
    else:
        raise ValueError("unknown chart type " + kind)
    ax.set_title(spec["title"], fontsize=16, fontweight="bold", loc="left", color="#0f172a", pad=14)
    ax.yaxis.set_major_formatter(_fmt(spec.get("yfmt", "")))
    if spec.get("xlabel"): ax.set_xlabel(spec["xlabel"], fontsize=12, color="#475569")
    if spec.get("ylabel"): ax.set_ylabel(spec["ylabel"], fontsize=12, color="#475569")
    ax.grid(axis="y", color="#e2e8f0"); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color("#cbd5e1")
    ax.tick_params(colors="#475569", labelsize=11)
    if len(spec["series"]) > 1:
        if kind == "stacked": ax.legend(frameon=False, fontsize=11, loc="upper center", ncol=len(spec["series"]))
        else: ax.legend(frameon=False, fontsize=11)
    note = spec.get("note", "")
    fig.text(0.01, 0.01, (note + "  " if note else "") + "investsmartedge.com - illustration, not a forecast", fontsize=9, color="#64748b")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    return W, H
