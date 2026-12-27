# Six-channel motor imagery check

**Offline public data only.** A classifier can distinguish left from right more often than chance in the pooled data and still be poor at deciding when to act. The two fixed models below often abstained during a task and issued many false commands before cues. Neither is ready to drive an actuator. The Neuronic electronics were never part of this test.

## Reproduce the run

Use an isolated Python 3.13 environment. From the repository root in PowerShell, run the following. Omit `--download` with the 18 original files already present. The default is offline. Add `--subject 1` to check one session pair quickly.

```powershell
python -m venv "$env:TEMP\neuronic-ml"
$py = "$env:TEMP\neuronic-ml\Scripts\python.exe"
& $py -m pip install -r ml/requirements.txt
& $py -m pytest -q ml
& $py ml/baseline.py "$HOME\neuronic-data\bnci-001-2014" --download --aggregate
```

Compare the printed summary to [results.json](results.json). Without `--aggregate` the program also prints per-pair counts, quality cutoffs and calibration margins. The recorded run used Windows, Python 3.13.14, NumPy 2.2.3 and SciPy 1.17.1. The [hash list](bnci_001_2014.json) identifies the original downloaded MATLAB files. The loader checks every file before opening it and refuses to replace a different local file. Keep the data and any session-level exports outside Git. CI uses generated examples only.

Source credit goes to the Institute for Knowledge Discovery, Graz University of Technology, [BNCI 001-2014](https://bnci-horizon-2020.eu/database/data-sets), released as BCI Competition IV 2a under [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/). See [Tangermann et al., 2012](https://doi.org/10.3389/fnins.2012.00055) and the [original protocol, Figures 2 and 3](https://www.bbci.de/competition/iv/desc_2a.pdf). This repository distributes the analysis and aggregate statistics. Get the recordings directly from Graz.

## What the numbers mean

Each of the nine people contributed a training day and a separate evaluation day. These are within-person models and each person has the same number of test trials. All percentages in the command rows use **all 1,296 left/right trials**, including vetoes. A forced choice asks only which hand won. It ignores abstention. The idle proxy consists of 2,592 short pre-cue windows, 69.12 minutes in total.

| Held-out day | Spectral baseline | Spectral + spatial, exploratory |
| --- | ---: | ---: |
| Forced left/right accuracy | 56.64% | 61.57% |
| Range across nine people | 47.22–66.67% | 50.00–77.78% |
| Median across people | 54.86% | 57.64% |
| Forced accuracy without the 113 annotated trials | 57.40% | 62.21% |
| Also exclude large eye excursions, 1,171 trials remain | 57.39% | 62.43% |
| Correct command | 111 (8.56%) | 164 (12.65%) |
| Wrong command | 49 (3.78%) | 103 (7.95%) |
| No command | 1,136 (87.65%) | 1,029 (79.40%) |
| False commands before cues | 108 (1.563/min) | 91 (1.317/min) |

Here are the command counts, including all vetoes in the no-command column.

| Model | True window | No command | Left | Right |
| --- | --- | ---: | ---: | ---: |
| Spectral | Pre-cue | 2484 | 44 | 64 |
| Spectral | Left | 561 | 57 | 30 |
| Spectral | Right | 575 | 19 | 54 |
| With spatial features | Pre-cue | 2501 | 40 | 51 |
| With spatial features | Left | 511 | 59 | 78 |
| With spatial features | Right | 518 | 25 | 105 |

## Protocol and limits

1. Read the six task runs per day at 250 Hz. Use EEG electrodes 2, 6, 8, 12, 14 and 18 in Figure 3, in that order. This subset models a channel budget. It makes no claim about the future cap, references or board noise. Use the supplied filtering. No neighboring trial contributes to a feature.
2. Keep whole trials and sessions together. The interval [0.2, 1.8) seconds after trial onset is an **idle proxy** on every trial. The left/right task interval is [4.2, 5.8) seconds after trial onset, or [2.2, 3.8) after cue onset. Feet and tongue contribute pre-cue windows only. Each window is 400 samples. A task decision can occur 3.8 seconds after the cue, plus any processing or transport delay.
3. Fit separately per person on the first four `T` runs, excluding marked trials. Demean each window, apply a Hann taper and take log mean squared FFT magnitudes at 8–12 and 13–30 Hz per channel. Fit linear discriminant analysis with equal priors, 25% diagonal shrinkage and a small numerical ridge. The second model adds log powers from common spatial patterns (CSP) at 8–30 Hz. Train the two contrasts on left vs right and task vs pre-cue, shrink normalized covariance 10% toward isotropic and keep two filters at each end of each spectrum.
4. Veto a decision above either training 99th percentile of maximum EEG peak-to-peak or maximum 30–45 Hz log power. This rejected 179 task and 417 pre-cue windows. Use all 96 pre-cue windows from the last two `T` runs for the 95th percentile of the winning hand score minus the idle score. Use the higher sample quantile. Only a strictly larger margin without a veto issues a command.
5. Score the paired `E` day without refitting. Artifact tags and eye channels never enter evaluation predictions. For a sensitivity check, exclude annotated task trials and then those exceeding the training 95th percentile of maximum eye-channel peak-to-peak. Similar scores after this screen cannot exclude muscle, eye, visual-cue or other confounds.

The spatial comparison was added after the initial baseline result was seen. Its score is exploratory. The task is a two-hand subset with an added pre-cue class, so these numbers do not reproduce the original four-class competition score. Fixation and expectation can differ from free rest. Each short window has a single decision, and the same person contributes many related trials. The rate cannot predict continuous use. False pre-cue counts for the spatial model ranged from 0 to 35 per person in 7.68 minutes each.

## Does one participant change the conclusion?

The [aggregate file](results.json) reports paired differences for the exploratory spatial model minus the spectral model. On the same 1,296 task windows, the spatial model produced **53 more correct commands and 54 more wrong commands**. It abstained less. The reported gain in correct responses alone would be misleading.

| Difference | Mean | Range after omitting one person | Paired resampling, central 95% |
| --- | ---: | ---: | ---: |
| Correct commands, percentage points | +4.09 | +2.34 to +5.38 | −0.39 to +9.26 |
| Wrong commands, percentage points | +4.17 | +1.48 to +5.12 | 0.00 to +10.26 |
| False commands per pre-cue minute | −0.25 | −0.37 to +0.03 | −0.93 to +0.30 |

The false-command rate fell for four people, rose for four and tied for one. Dropping just one participant can reverse the average direction. Each omission recomputes the summary of the remaining pairs, without refitting. Each of 10,000 bootstrap draws samples nine whole participant pairs with replacement (seed 1299) and averages their within-person differences. The endpoints are the 2.5th and 97.5th percentiles. With only nine people, these are descriptive sensitivity checks. They do not measure performance on new users or continuous idle time. No thresholds, features or splits changed. The single-pair command omits this calculation.

For the next comparison, freeze the protocol first and use a separate evaluation set with sustained rest, natural distractors and independently marked events. Measure per-session false activations, latency, missed commands and stability under a fixed decision cadence. Keep the present results as the reference. No acquisition from a person or animal is part of this workflow.
