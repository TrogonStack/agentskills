---
name: run-controlled-experiments
description: Use when designing a controlled experiment, tracking changing settings across runs, or deciding whether a particular change caused an observed result, especially when a benchmark, bug reproduction, or before-and-after comparison changed several things at once.
---

# Run controlled experiments

To measure the effect of one change, compare conditions that differ only in the factor under study. Isolating variables applies the *ceteris paribus* principle (“all other things being equal”). One factor at a time (OFAT) puts it into practice.

## Make the comparison

1. Frame an answerable question. Name the factor, its baseline and treatment settings, and the outcome you will measure the same way in both conditions.
2. Start both conditions from a comparable state. Hold other plausible causes constant, including inputs, workload, and measurement procedure. Let consequences of the intervention vary. For example, if a larger cache improves latency by reducing disk reads, fixing the disk-read count would hide part of the effect.
3. When results fluctuate, repeat both conditions and compare the difference with ordinary run-to-run variation. If timing could favor one setting, interleave or randomize the order and reset any state that carries over between runs.
4. Report the observed difference and the conditions under which it held. A second change that tracks the treatment and could explain the outcome is a confounding variable. If you cannot separate its effect, describe the combined observation and identify the comparison that would isolate the factor.

## Keep an experiment log

When running an experiment or reconstructing one from evidence, maintain a chronological log in the project's existing notebook, benchmark output, or investigation record. Keep the project’s existing format. When a log will be extended, queried, or handed off to another tool, use structured records. YAML works well for hand-edited notes, TOML fits a project that already uses it, and JSON Lines allows a collector to append each run as a separate record. A small Markdown table works for a one-off comparison. For a proposed experiment, supply the fields to collect and leave observations empty until a run occurs.

- **Define the comparison once.** Record the question, the outcome and its unit or pass criterion, and how it will be measured. Choose a field for the factor under test and for each condition that could change the interpretation. Record shared settings once if they are stable across the cited runs.
- **Capture effective settings at run time.** Give each attempt a run ID and a timestamp or observation window. Record actual values or link to an immutable configuration snapshot that includes overrides. If a setting changes during a run, log when it changed and which observations fall on each side. Mark an aggregate that spans the change as mixed.
- **Attach the observation to the run.** Record the measured value or symptom, its evidence source, and any deviation. Keep failed or interrupted attempts with their status. Mark missing values as unknown. A later configuration edit cannot establish an earlier value.
- **Preserve history.** Append each repeat, rollback, or correction. Link corrections to the original run. When drawing a conclusion, cite the comparable run IDs, state the difference, and identify any runs whose conditions prevent attribution.

## Example

Suppose a build finishes faster after increasing the worker count. To test whether extra workers shorten a clean build, measure wall-clock seconds for the same build command, revision, and machine. The illustrative log records the settings that varied. Each job log contains the effective worker count, cache restore status, and elapsed time.

```yaml
question: Does increasing the worker count shorten a clean build?
measure: elapsed wall-clock seconds
controls:
  revision: build-17
  machine: runner-1
  command: make all
runs:
  - id: A
    start_utc: "09:00"
    settings: {workers: 4, cache_at_start: empty}
    observed: {elapsed_seconds: 80}
    evidence: job-101.log
  - id: B
    start_utc: "09:10"
    settings: {workers: 8, cache_at_start: restored}
    observed: {elapsed_seconds: 44}
    evidence: job-102.log
  - id: C
    start_utc: "09:20"
    settings: {workers: 8, cache_at_start: empty}
    observed: {elapsed_seconds: 66}
    evidence: job-103.log
```

B changed both worker count and cache state relative to A. A and C both started with empty caches. C finished 14 seconds faster. Repeat that pair to estimate run-to-run variation before treating 14 seconds as the expected improvement.

If the question is whether eight workers help **more with a cold cache than a warm one**, test both worker counts in each cache condition. Compare the worker-count effects across the two conditions. An OFAT comparison at a single cache setting cannot reveal that interaction.
