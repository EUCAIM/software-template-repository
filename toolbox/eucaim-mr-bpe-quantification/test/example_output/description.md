# Expected output

`results.csv` is the expected output for the test case in `../example_input/`.
The outputs are not bit-for-bit deterministic: small numerical differences may
occur between CPU types and thread configurations.

## What to check

The test passes if `results.csv` is produced and matches `results.csv` in this
folder as follows:

- `BPE%`: absolute deviation of at most 1.0 percentage points.
- `Category`: identical.
- `HighlightedVolume`: informative only, not compared.
- `patient_id`, `study_uid`, `series_uid`: identical (taken from
  `imaging_mandatory_view.csv`).
