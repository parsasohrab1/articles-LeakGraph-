"""Prevalence, interval estimates, and diameter strata for the BattLeDIM alarms.

Hour-level precision is easy to over-read when three quarters of 2019 hours
already sit in a labeled emergence window. This script adds Wilson intervals,
the gap between precision and that base rate, and 2019 detection by leak
diameter. The synthetic graph study already stored in research/results.json
is copied in unchanged and kept separate from the simulated SCADA benchmark.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from leakgraph.battledim import (
    EVAL_END,
    EVAL_START,
    emergence_end,
    load_hourly,
    load_leaks,
)

ROOT = Path(__file__).resolve().parents[1]


def wilson(k: int, n: int, z: float = 1.96) -> dict:
    if n <= 0:
        return {"k": k, "n": n, "rate": None, "low": None, "high": None}
    p = k / n
    den = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / den
    return {"k": k, "n": n, "rate": p, "low": centre - half, "high": centre + half}


def first_delay(leak, hours, alert):
    hour_end = hours + np.timedelta64(1, "h")
    overlap = (hours < emergence_end(leak)) & (hour_end > leak.start) & alert
    found = np.flatnonzero(overlap)
    if found.size == 0:
        return None
    return float(max(0.0, (hours[found[0]] - leak.start) / np.timedelta64(1, "h")))


def diameter_block(leaks, hours, scores, thresholds: dict) -> dict:
    year = [lk for lk in leaks if EVAL_START <= lk.start < EVAL_END]
    diameters = np.array([lk.diameter_m for lk in year])
    cut = float(np.median(diameters))
    rules = thresholds
    # calibration mask is applied by the caller; hours here are 2019 only
    out = {"median_diameter_m": cut, "rules": {}}
    for name, threshold in rules.items():
        alert = scores > threshold
        rows = []
        for lk in year:
            delay = first_delay(lk, hours, alert)
            rows.append(
                {
                    "link_id": lk.link_id,
                    "leak_type": lk.leak_type,
                    "diameter_m": lk.diameter_m,
                    "large": lk.diameter_m >= cut,
                    "detected": delay is not None,
                    "delay_hours": delay,
                }
            )
        def rate(pred, rows=rows):
            chosen = [r for r in rows if pred(r)]
            hit = sum(r["detected"] for r in chosen)
            delays = [r["delay_hours"] for r in chosen if r["delay_hours"] is not None]
            return {
                "n": len(chosen),
                "detected": hit,
                "detection_rate": None if not chosen else hit / len(chosen),
                "median_delay_hours": None if not delays else float(np.median(delays)),
            }
        out["rules"][name] = {
            "threshold": None if not np.isfinite(threshold) else float(threshold),
            "all": rate(lambda r: True),
            "abrupt": rate(lambda r: r["leak_type"] == "abrupt"),
            "incipient": rate(lambda r: r["leak_type"] == "incipient"),
            "diameter_below_median": rate(lambda r: not r["large"]),
            "diameter_at_or_above_median": rate(lambda r: r["large"]),
            "leaks": rows,
        }
    return out


def run() -> dict:
    leaks = load_leaks(ROOT / "data" / "leaks.csv")
    hours, scores, onset = load_hourly(ROOT / "data" / "hourly_scores.csv")
    order = np.argsort(hours.astype("datetime64[h]").astype(np.int64))
    hours, scores, onset = hours[order], scores[order], onset[order]
    published = json.loads((ROOT / "research" / "results.json").read_text(encoding="utf-8"))
    batt = published["battledim"]
    ev = hours >= EVAL_START
    cal = (hours < EVAL_START) & ~onset
    # Lifetime occupancy: hours inside any leak's published start-end, not only the emergence window.
    life = np.zeros(hours.shape[0], dtype=bool)
    times = hours.astype("datetime64[m]")
    for lk in leaks:
        life |= (times >= lk.start) & (times < lk.end)
    hour = batt["hour_level_2019"]
    intervals = {}
    for name, row in hour.items():
        intervals[name] = {
            "precision": wilson(row["tp"], row["tp"] + row["fp"]),
            "recall": wilson(row["tp"], row["tp"] + row["fn"]),
            "false_alarm_rate": wilson(row["fp"], row["fp"] + row["tn"]),
            "precision_minus_onset_rate": row["precision"] - batt["evaluation_onset_rate"],
        }
    far_cal = batt["calibration_false_alarm_rate"]
    return {
        "benchmark": "BattLeDIM L-Town EPANET simulation, not a field network",
        "doi": "10.5281/zenodo.4017659",
        "onset_definition": "hour meets a labeled emergence window: start to peak, at least 24 h",
        "evaluation_onset_rate": batt["evaluation_onset_rate"],
        "fraction_2019_hours_inside_any_leak_lifetime": float(life[ev].mean()),
        "n_2019_hours": int(ev.sum()),
        "n_calibration_hours": int(cal.sum()),
        "wilson95": intervals,
        "calibration_false_alarm_wilson95": {
            "conformal": wilson(
                round(far_cal["conformal"] * int(cal.sum())),
                int(cal.sum()),
            )
        },
        "diameter": diameter_block(
            leaks,
            hours[ev],
            scores[ev],
            {
                "simple_threshold": batt["simple_threshold"],
                "conformal": batt["conformal_threshold"],
            },
        ),
        "synthetic_graph": published["synthetic"],
        "published_events_2019": batt["events_2019"],
        "published_hour_level_2019": hour,
        "conformal_threshold": batt["conformal_threshold"],
        "simple_threshold": batt["simple_threshold"],
    }


def figures(result: dict) -> None:
    fig_dir = ROOT / "results" / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    hour = result["published_hour_level_2019"]
    labels = ["simple", "conformal"]
    keys = ["simple_threshold", "conformal"]

    def series(metric):
        return [hour[k][metric] for k in keys]

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    x = np.arange(2)
    w = 0.25
    for i, metric in enumerate(("precision", "recall", "false_alarm_rate")):
        ax.bar(x + (i - 1) * w, series(metric), w, label=metric.replace("_", " "))
    ax.axhline(result["evaluation_onset_rate"], color="black", ls="--", lw=0.8, label="onset base rate")
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1.05)
    ax.set_title("2019 hour-level rates on simulated L-Town")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig01_hour_rates.png", dpi=160)
    plt.close()

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    far = [result["wilson95"][k]["false_alarm_rate"] for k in keys]
    ax.bar(x, [row["rate"] for row in far], color=["#4c78a8", "#f58518"])
    ax.errorbar(x, [row["rate"] for row in far], yerr=[
        [row["rate"] - row["low"] for row in far],
        [row["high"] - row["rate"] for row in far],
    ], fmt="none", color="black", capsize=4)
    ax.axhline(0.10, color="black", ls="--", lw=0.8)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1)
    ax.set_ylabel("False-alarm rate")
    ax.set_title("2019 false-alarm rate with Wilson 95% interval")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig02_far_wilson.png", dpi=160)
    plt.close()

    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    gap = [result["wilson95"][k]["precision_minus_onset_rate"] for k in keys]
    ax.bar(labels, gap, color=["#4c78a8", "#f58518"])
    ax.axhline(0, color="black", lw=0.8)
    ax.set_ylabel("Precision minus onset base rate")
    ax.set_title("Hour-level precision barely exceeds the base rate")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig03_precision_gap.png", dpi=160)
    plt.close()

    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    events = result["published_events_2019"]
    ax.bar(x - 0.15, [events[k]["detected_within_24h"] for k in keys], 0.3, label="events within 24 h")
    ax.bar(x + 0.15, series("recall"), 0.3, label="hour-level recall")
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1.05)
    ax.set_title("Event hits are not the same as hour-level skill")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig04_event_vs_hour.png", dpi=160)
    plt.close()

    syn = result["synthetic_graph"]["runs"]
    sensors = [4, 8, 12]
    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    ax.plot(sensors, [syn[f"sensors_{n}"]["same_conditions"]["top1"] for n in sensors], marker="o", label="graph top-1")
    ax.plot(sensors, [syn[f"sensors_{n}"]["same_conditions"]["baseline_top1"] for n in sensors], marker="s", label="largest-drop sensor")
    ax.set_xlabel("Sensors on the synthetic 8×8 grid")
    ax.set_ylabel("Top-1 hit rate")
    ax.set_title("Synthetic graph localisation, same-condition runs")
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "fig05_synthetic_top1.png", dpi=160)
    plt.close()

    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    ax.plot(sensors, [syn[f"sensors_{n}"]["demand_noise_x3"]["conformal_coverage"] for n in sensors], marker="o", label="coverage, 3× demand noise")
    ax.plot(sensors, [syn[f"sensors_{n}"]["recalibrated_on_100_shifted"]["mean_set_size"] for n in sensors], marker="s", label="set size after recalibration")
    ax.set_xlabel("Sensors")
    ax.set_title("Shift breaks coverage; recalibration inflates the set")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig06_synthetic_shift.png", dpi=160)
    plt.close()


def main() -> None:
    result = run()
    dest = ROOT / "results" / "scientific_layer.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, indent=1), encoding="utf-8")
    figures(result)
    print("wrote", dest)


if __name__ == "__main__":
    main()
