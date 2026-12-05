# Static analysis

Command:

```text
pio check -e rtspark_f407zg_hsi --severity high --severity medium
```

Tool: PlatformIO `ststm32@20.0.0` + cppcheck.

## First run

The first run reported one HIGH issue:

```text
firmware/src/app_tasks.c:76: [high:error]
Expression '.sequence=sequence++' depends on order of evaluation of side effects
[unknownEvaluationOrder]
```

The sequence increment was split from the designated initializer:

```c
const uint32_t heartbeat_sequence = sequence;
sequence++;
const SensorHeartbeat heartbeat = {
    .sequence = heartbeat_sequence,
    ...
};
```

## Re-run

```text
Checking rtspark_f407zg_hsi > cppcheck
No defects found
PASSED
Duration: 00:03:25.297
```

No HIGH or MEDIUM findings remain. The `pio run` build also succeeds after the
change.
