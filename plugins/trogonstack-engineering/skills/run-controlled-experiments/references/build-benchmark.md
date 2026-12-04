# Build benchmark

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

## Using a dashboard as evidence

Suppose the build runner already exports a gauge named `build_duration_seconds` on completion. For run C, a compact entry could read “Job 103, eight workers, empty cache, 66 s,” followed by a link to the Build duration panel filtered to job 103 over the run's absolute UTC window. The same panel filtered to job 101 supplies the baseline. Use the panel and metric names that actually exist in the project.

For an aggregate such as p95 request latency, record the statistic, unit, and relevant filters or query alongside the comparison if the panel link does not preserve them. Use comparable windows for both conditions. If a panel includes unrelated traffic or a window spans a configuration change, describe that limitation before attributing the difference to the change. An individual job log may give a more precise measurement.
