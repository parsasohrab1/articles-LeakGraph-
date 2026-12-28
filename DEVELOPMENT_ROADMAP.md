# LeakGraph — benchmark-hardening and product recovery plan

Trigger: CMPB-D-26-10842, decision dated 2026-12-27. The editor stated that the submission was in scope but lacked sufficient novelty. The submitted title reports that a conformal threshold did not meet its false-alarm target. This plan treats that failure as a product requirement, not a result to hide.

## Current repository status
The inspected default-branch root contains only a minimal README. No executable detector, benchmark data manifest, model artifacts, test suite, or result package was present in the inspected repository snapshot. No TRL 5 claim is supportable from this snapshot.

## Product definition
LeakGraph is an auditable leak-alarm decision-support prototype for water-distribution SCADA. It must distinguish event detection, localization, alarm burden, and operator response. BattLeDIM/L-Town is a simulated benchmark derived from a real network; it is not field deployment evidence.

## Public benchmark and data placement
Primary benchmark: BattLeDIM Zenodo dataset, DOI 10.5281/zenodo.4017659.
- Preserve original archives unchanged in a raw-data area or fetch them reproducibly by script.
- Store source URL, DOI, retrieval timestamp, file size, checksum, licence, and file list in a machine-readable manifest.
- Keep large raw SCADA archives out of Git history; use release assets or external dataset storage.
- Separate historical/calibration data from evaluation-period data as prescribed by the benchmark.
- Label all L-Town measurements/network evidence as benchmark or simulation evidence, not live utility measurements.

## Required novelty beyond a single conformal threshold
1. Dependence-aware calibration: compare split conformal with blocked/rolling calibration and temporal dependence diagnostics.
2. Alarm-budget control: report false alarms per sensor-day and network-day, event-level precision/recall, detection delay, and localization accuracy. Pointwise coverage alone is insufficient.
3. Regime-conditioned monitoring: evaluate demand/season/time-of-day strata and distribution shift; report where the target false-alarm rate fails.
4. Drift response: compare static, rolling, and drift-triggered recalibration, including recovery time and alarm bursts.
5. Operational usefulness: measure lead time, duplicate alarms, persistence, and localization confidence; include human-review/acknowledgement state.
6. Cross-network generalization: add an independently sourced network benchmark or clearly labelled EPANET transfer study. Generated data must never be described as field data.

## Baselines and protocol
Compare engineering/statistical residual thresholds, CUSUM or EWMA, isolation forest/gradient boosting where labels permit, and the proposed graph/temporal model. Use chronological splits, event-level grouping, leakage checks, multiple seeds, confidence intervals, and ablations for graph structure, temporal context, and calibration strategy.

Required metrics: event-level detection precision/recall/F1; false alarms per sensor-day and network-day; median and 90th-percentile detection delay; localization hit@k and topology error; calibration coverage and set size where applicable; performance by demand regime and drift period.

## TRL gates
- TRL 2–3: requirements, data schema, benchmark ingestion, baseline detector.
- TRL 4: integrated, tested detector replayed against the full public benchmark with reproducible event-level metrics and failure cases.
- TRL 5 candidate: integrated prototype demonstrated in a relevant utility-like environment with independent network validation, SCADA replay, operator workflow, latency/availability evidence, and safety controls. BattLeDIM alone is not field validation.

## Release checklist
- [ ] Reproducible BattLeDIM download and checksum manifest
- [ ] Benchmark split and leakage audit
- [ ] Pointwise and event-level evaluation
- [ ] False-alarm budget analysis by operating regime
- [ ] Blocked/rolling calibration and drift experiments
- [ ] Independent second-network validation
- [ ] Reproducible tests, lockfile, CI, figures, and tables
- [ ] Honest limitation statement separating simulated benchmark from field evidence

Current status: roadmap committed; no dataset has been downloaded and no model has been trained in this commit.