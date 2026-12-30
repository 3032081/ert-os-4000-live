# Backup `arr` contract review — Wave J

Date: 2026-12-31  
Base: `main@367c760c0c86727ab1affa0df90e160470e54534`  
Task: `chatgpt/fix-backup-arr-contract`

## Result

The suspected application defect is **not reproduced in the current code**. The failing assertion in `tests/export_formats_c072cb1.py` expects `backup.data.files[*].count == 16` after setting `S.count = 32` and disabling one reading. That expectation conflates physical electrode count with the number of active readings.

The backup contract stores:

- `count`: the physical electrode count, from `saveLastSession()`;
- `arr`, `spacingVal`, `unit`, `startLat`, `startLon`, `targetDepthM`: survey geometry;
- `scanIdx` and `readingsCount`: progress metadata;
- `off`: inactive reading quadrupoles, produced by `offState()`.

`offState()` is applied by `applyOff()` after the survey is rebuilt, so an inactive reading is represented without changing the physical electrode count. Changing `count` to the active-reading count would make restore rebuild the wrong geometry and would violate `okSurvey()`, whose `count` whitelist is explicitly electrode counts.

## Test interpretation

For the existing scenario (32 electrodes, one inactive reading), a correct contract check is:

1. `count == 32`;
2. `readingsCount == 32` (or the grid-derived count);
3. `scanIdx == 17`;
4. `arr == selected array`, `spacingVal == 2`;
5. `off` contains the disabled reading's `quadKey`;
6. after `applyOff()`, that reading remains inactive.

The current test's `len(rows) == 16` check is valid for exported active rows, but its `survey.get('count') == 16` assertion is not. This branch records the root cause only; no application code was changed.

## Safety

No hardware command, 1200V circuit action, or simulation-notice change was made.
