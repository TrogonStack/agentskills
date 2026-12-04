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

## Record enough to interpret the result

Keep each observation alongside the settings that produced it. For a quick comparison, a sentence can carry the whole record. For example, “On the same clean build, four workers took 80 s and eight took 66 s.” For a proposed experiment, describe what to change and measure. Record results when they exist.

For repeated trials, extend the project's existing notes or benchmark output. Choose fields to suit the question. A job link may already identify the run, its settings, and its evidence. Record shared conditions once. Include times or observation windows when the order of events matters.

If a setting changes mid-run, record when it changed if known. Treat a measurement spanning that change as mixed. If a missing setting could change the conclusion, say what is unknown. Keep failed attempts and corrections visible when interpreting the run history.

Use structured records when someone needs to extend, parse, or hand off the log. Follow the project's conventions for YAML, TOML, or JSON, or use JSON Lines for an append-only collector.

When existing telemetry measures the outcome, tie the run to that metric. A Grafana panel link with the run’s absolute time range and relevant filters can serve as the evidence. Capture the value and unit if the result needs to survive dashboard edits. See the [build benchmark](references/build-benchmark.md) for a worked example.
