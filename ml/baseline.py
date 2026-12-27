"""Fixed, subject-specific left/right motor imagery benchmark for BNCI 001-2014.

Run on the unmodified public files. No device I/O, no participant recordings in output.
The exact split, idle proxy and rejection policy are specified in ml/README.md.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import tempfile
from urllib.request import urlopen

import numpy as np
from scipy.io import loadmat
from scipy.linalg import eigh

URL = "https://bnci-horizon-2020.eu/database/data-sets/001-2014/"
FS = 250
EEG = (1, 5, 7, 11, 13, 17)  # zero based. Dataset Figure 3 electrodes 2, 6, 8, 12, 14 and 18.
EOG = (22, 23, 24)
WINDOW = 400
LABELS = ["idle proxy", "left", "right"]
HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Windows:
    run: np.ndarray
    y: np.ndarray
    artifact: np.ndarray
    eeg: np.ndarray
    eog_span: np.ndarray
    quality: np.ndarray
    covariance: np.ndarray


def extract(runs: list) -> Windows:
    """One pre-cue window per trial. One task window per left/right trial."""
    trial_runs = [run for run in runs if np.size(run["trial"])]
    if len(trial_runs) != 6:
        raise ValueError("expected six complete task runs per session")
    waves, labels, groups, flagged = [], [], [], []
    for group, run in enumerate(trial_runs):
        x = run["X"]
        labels_here = np.asarray(run["y"], int)
        flags = np.asarray(run["artifacts"], int)
        starts = np.asarray(run["trial"], int) - 1  # MATLAB sample numbers start at 1
        if (run["fs"] != FS or x.ndim != 2 or x.shape[1] != 25 or
                list(run["classes"])[:2] != ["left hand", "right hand"] or
                len(starts) != 48 or len(flags) != 48 or not np.isin(flags, [0, 1]).all() or
                not np.array_equal(np.bincount(labels_here, minlength=5), [0, 12, 12, 12, 12]) or
                starts[0] < 0 or np.min(np.diff(starts)) < 1450 or starts[-1] + 1450 > len(x)):
            raise ValueError(f"unexpected run, labels or timing in task run {group + 1}")
        for onset, label, artifact in zip(starts, labels_here, flags):
            for offset, target in [(50, 0), (1050, int(label))]:
                if target > 2:
                    continue
                waves.append(x[onset + offset:onset + offset + WINDOW, EEG + EOG])
                labels.append(target)
                groups.append(group)
                flagged.append(bool(artifact))
    raw = np.asarray(waves, dtype=float)
    if not np.isfinite(raw).all():
        raise ValueError("nonfinite data in a selected window")
    # EOG is reserved for an artifact sensitivity analysis, never classification.
    eog_span = np.ptp(raw[:, :, len(EEG):], axis=1).max(axis=1)
    raw = raw[:, :, :len(EEG)]
    spectrum = np.fft.rfft((raw - raw.mean(axis=1, keepdims=True)) *
                           np.hanning(WINDOW)[None, :, None], axis=1)
    power = np.abs(spectrum) ** 2
    freq = np.fft.rfftfreq(WINDOW, 1 / FS)

    def band(lo, hi):
        return np.log(np.maximum(power[:, (freq >= lo) & (freq <= hi)].mean(axis=1), 1e-18))

    features = np.stack([band(8, 12), band(13, 30)], axis=2)
    eeg = features.reshape(len(raw), -1)
    quality = np.column_stack((np.ptp(raw[:, :, :6], axis=1).max(axis=1),
                                band(30, 45)[:, :6].max(axis=1)))
    # The window is self-contained. No filter can mix a trial with its neighbor or a cue with idle.
    selected = spectrum[:, (freq >= 8) & (freq <= 30)]
    covariance = (selected.conj().transpose(0, 2, 1) @ selected).real
    return Windows(np.array(groups), np.array(labels), np.array(flagged), eeg, eog_span, quality, covariance)


def fit_lda(x: np.ndarray, y: np.ndarray):
    """Equal class priors, shrink pooled covariance 25% toward its diagonal."""
    if min(np.bincount(y, minlength=3)) < 2 or not np.isfinite(x).all():
        raise ValueError("too few usable training examples")
    means = np.stack([x[y == i].mean(axis=0) for i in range(3)])
    residual = x - means[y]
    cov = residual.T @ residual / (len(x) - 3)
    cov = .75 * cov + .25 * np.diag(np.diag(cov)) + 1e-9 * np.eye(x.shape[1])
    weights = np.linalg.solve(cov, means.T)
    intercept = -.5 * np.sum(means.T * weights, axis=0)
    return lambda new: new @ weights + intercept


def margin(scores):
    return scores[:, 1:].max(axis=1) - scores[:, 0]


def fit_csp(covariance, labels):
    """Fixed common spatial patterns (CSP) contrast for both direction and task vs pre-cue."""
    unit = covariance / np.maximum(np.trace(covariance, axis1=1, axis2=2)[:, None, None], 1e-18)
    projections = []
    for left, right in ((labels == 1, labels == 2), (labels > 0, labels == 0)):
        a, b = [0.9 * unit[mask].mean(axis=0) + 0.1 * np.eye(6) / 6 for mask in (left, right)]
        _, basis = eigh(a, a + b)
        projections.append(basis[:, [0, 1, -2, -1]])
    projection = np.column_stack(projections)

    def transform(covs):
        projected = np.einsum("ic,nij,jc->nc", projection, covs, projection)
        return np.log(np.maximum(projected, 1e-18))

    return transform


def fit(training: Windows, use_csp=False):
    fit_rows = (training.run < 4) & ~training.artifact
    calibration = (training.run >= 4) & (training.y == 0)
    if min(np.bincount(training.y[fit_rows], minlength=3)) < 2 or calibration.sum() != 96:
        raise ValueError("empty fit or unexpected calibration split")
    if use_csp:
        spatial = fit_csp(training.covariance[fit_rows], training.y[fit_rows])
        features = lambda w: np.column_stack((w.eeg, spatial(w.covariance)))
    else:
        features = lambda w: w.eeg
    eeg_lda = fit_lda(features(training)[fit_rows], training.y[fit_rows])
    def predict(w):
        return eeg_lda(features(w))

    eog_cut = np.quantile(training.eog_span[fit_rows], .95, method="higher")
    cuts = np.quantile(training.quality[fit_rows], .99, axis=0, method="higher")
    threshold = np.quantile(margin(predict(training)[calibration]), .95, method="higher")
    return predict, cuts, float(threshold), int(fit_rows.sum()), float(eog_cut)


def matrix(y, prediction):
    counts = np.zeros((3, 3), dtype=int)
    np.add.at(counts, (y, prediction), 1)
    return counts.tolist()


def evaluate(model, held: Windows) -> dict:
    eeg_model, cuts, threshold, rows, eog_cut = model
    scores = eeg_model(held)
    forced = scores[:, 1:].argmax(axis=1) + 1
    veto = (held.quality > cuts).any(axis=1)
    command = np.where(~veto & (margin(scores) > threshold), forced, 0)
    task = held.y > 0
    clean = task & ~held.artifact
    small_eog = clean & (held.eog_span <= eog_cut)
    # Ground-truth artifact tags are only used for reporting on the evaluation day.
    return {"fit_windows": rows, "calibration_idle": 96, "threshold": threshold, "quality_cuts": cuts.tolist(),
            "confusion": matrix(held.y, command),
            "forced_choice": matrix(held.y[task], forced[task]),
            "eog_span_cut": eog_cut, "eog_screened": matrix(held.y[small_eog], forced[small_eog]),
            "unflagged_choice": matrix(held.y[clean], forced[clean]),
            "flagged_task_trials": int((task & held.artifact).sum()),
            "vetoed_task": int((task & veto).sum()), "vetoed_idle": int((~task & veto).sum())}


def metrics(results):
    def total(key):
        return np.sum([row[key] for row in results], axis=0)

    def accuracy(key):
        m = total(key)
        return float(np.trace(m) / m.sum()) if m.sum() else None

    m = total("confusion")
    false = int(m[0, 1:].sum())
    minutes = float(m[0].sum()) * WINDOW / FS / 60
    return {"confusion": m.tolist(), "task_trials": int(m[1:].sum()),
            "forced_accuracy": accuracy("forced_choice"), "unflagged_accuracy": accuracy("unflagged_choice"),
            "eog_screened_accuracy": accuracy("eog_screened"),
            "eog_screened_trials": int(total("eog_screened").sum()),
            "forced_confusion": total("forced_choice").tolist(),
            "vetoed_idle": sum(r["vetoed_idle"] for r in results),
            "vetoed_task": sum(r["vetoed_task"] for r in results),
            "flagged_task_trials": sum(r["flagged_task_trials"] for r in results),
            "correct_command_rate": float(np.trace(m[1:, 1:]) / m[1:].sum()),
            "abstention_rate": float(m[1:, 0].sum() / m[1:].sum()),
            "wrong_command_rate": float((m[1, 2] + m[2, 1]) / m[1:].sum()),
            "idle_windows": int(m[0].sum()), "idle_proxy_minutes": minutes, "false_commands": false,
            "false_commands_per_idle_proxy_minute": false / minutes}


def fingerprint(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source(folder, name, digest, download):
    path = folder / name
    if download and not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            temporary = Path(temp) / name
            with urlopen(URL + name, timeout=90) as response, temporary.open("wb") as stream:
                while block := response.read(1024 * 1024):
                    stream.write(block)
            if fingerprint(temporary) != digest:
                raise ValueError(f"{name} differs from the reviewed data. Download discarded.")
            temporary.replace(path)
    if not path.exists() or fingerprint(path) != digest:
        raise ValueError(f"missing or different {name}. Expected the original file from {URL}")
    return extract(loadmat(path, simplify_cells=True)["data"])


def benchmark(folder: Path, subjects, download=False) -> dict:
    subjects = tuple(subjects)
    if not subjects or len(set(subjects)) != len(subjects) or not set(subjects) <= set(range(1, 10)):
        raise ValueError("expected unique session pairs in 1..9")
    if download and folder.resolve().is_relative_to(HERE.parent):
        raise ValueError("Use a private folder outside the repository.")
    hashes = json.loads((HERE / "bnci_001_2014.json").read_text(encoding="utf-8"))
    results, spatial_results = [], []
    for subject in subjects:
        first, second = [f"A{subject:02d}{suffix}.mat" for suffix in "TE"]
        training = source(folder, first, hashes[first], download)
        model, spatial = fit(training), fit(training, use_csp=True)
        held = source(folder, second, hashes[second], download)
        results.append({"pair": f"A{subject:02d}", **evaluate(model, held)})
        spatial_results.append({"pair": f"A{subject:02d}", **evaluate(spatial, held)})
    return {"source": "BNCI 001-2014 (Graz), public data only", "input": "six EEG channels, no Neuronic hardware",
            "rows_and_columns": LABELS, "decision_seconds_after_cue": 3.8, "results": results, "pooled": metrics(results),
            "exploratory_csp": {"results": spatial_results, "pooled": metrics(spatial_results)}}


def paired_sensitivity(spectral, spatial):
    """Paired differences across whole people. Never resample individual windows."""
    if len(spectral) != len(spatial) or len(spectral) < 2:
        raise ValueError("Need at least two complete participant pairs")
    other = {r["pair"]: r for r in spatial}
    names = [r["pair"] for r in spectral]
    if len(set(names)) != len(names) or set(names) != set(other):
        raise ValueError("Duplicate or unmatched participants")

    def rates(row):
        m = np.asarray(row["confusion"])
        if (m.shape != (3, 3) or m.dtype.kind not in "iu" or np.any(m < 0)
                or m.sum(axis=1).tolist() != [288, 72, 72]):
            raise ValueError("Expected the complete held-out day for each participant")
        return [100 * (m[1, 1] + m[2, 2]) / 144,
                100 * (m[1, 2] + m[2, 1]) / 144,
                m[0, 1:].sum() / (288 * WINDOW / FS / 60)]

    delta = np.array([rates(other[name]) for name in names]) - np.array([rates(r) for r in spectral])
    count = len(delta)
    leave_out = (delta.sum(axis=0) - delta) / (count - 1)
    draws = np.random.default_rng(1299).integers(count, size=(10000, count))
    distribution = delta[draws].mean(axis=1)
    result = {}
    for i, key in enumerate(("correct_command_pp", "wrong_command_pp", "false_per_proxy_minute")):
        result[key] = {
            "mean_delta": float(delta[:, i].mean()),
            "participants_lower_equal_higher": [int((delta[:, i] < 0).sum()), int((delta[:, i] == 0).sum()),
                                                 int((delta[:, i] > 0).sum())],
            "omit_one_range": [float(leave_out[:, i].min()), float(leave_out[:, i].max())],
            "bootstrap_percentile_95": np.percentile(distribution[:, i], [2.5, 97.5]).round(12).tolist(),
        }
    return result


def aggregate(result):
    """Report dispersion across people without saving any subject-specific model."""
    def describe(section):
        choices = [np.trace(row["forced_choice"]) / np.sum(row["forced_choice"]) for row in section["results"]]
        false = [sum(row["confusion"][0][1:]) for row in section["results"]]
        return {**section["pooled"], "forced_accuracy_min_median_max": np.percentile(choices, [0, 50, 100]).tolist(),
                "idle_false_counts_min_median_max": np.percentile(false, [0, 50, 100]).tolist()}

    info = {key: result[key] for key in ("source", "input", "rows_and_columns", "decision_seconds_after_cue")}
    summary = {**info, "pairs": len(result["results"]), "spectral": describe(result),
               "exploratory_csp": describe(result["exploratory_csp"])}
    if len(result["results"]) > 1:
        summary["spatial_minus_spectral"] = paired_sensitivity(
            result["results"], result["exploratory_csp"]["results"])
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory outside Git for A01T.mat etc.")
    parser.add_argument("--download", action="store_true", help="fetch the original files from BNCI if missing")
    parser.add_argument("--subject", type=int, choices=range(1, 10), help="one pair only (default all nine)")
    parser.add_argument("--aggregate", action="store_true", help="omit per-session details")
    args = parser.parse_args()
    if args.download and args.folder.resolve().is_relative_to(HERE.parent):
        parser.error("Use a private folder outside the repository.")
    result = benchmark(args.folder, [args.subject] if args.subject else range(1, 10), args.download)
    print(json.dumps(aggregate(result) if args.aggregate else result, indent=2, allow_nan=False))
