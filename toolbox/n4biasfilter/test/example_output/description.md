# Expected output

## The example input

One real prostate MR study in the EUCAIM CDM DICOM layout. It is the T2 series of
the public study already used by the Prostate Anatomies and Lesion Segmentor test case:

```text
example_input/
└── PCa-103808034543450420713903538956268257799/            # patient
    └── 1.3.6.1.4.1.58108.1.2552405149...3009/               # study
        └── t2_series/   30 *.dcm, 512x512, uint16
```

## What is in this directory

```text
example_output/
├── description.md
└── N4_filtered/
    └── <patient>/<study>/t2_series/   30 *.dcm (same file names as the input)
```

The tool always writes under an `N4_filtered` sub-directory of the output directory,
mirroring the input's `<patient>/<study>/<series>` structure. This is the directory the
CWL output `n4_filtered_dir` points to.

## Reproducing

With the CWL defaults (`-N`, 50 iterations, threshold 0.001, shrink factor 2, fitting level 5):

```bash
docker run --rm --user "$(id -u):$(id -g)" \
  -v "$PWD/test/example_input:/data/in:ro" \
  -v "$PWD/test/example_output:/data/out" \
  harbor.eucaim.cancerimage.eu/processing-tools/n4filter:1.9 \
  /data/in /data/out -N
```

## Not bit-for-bit deterministic

The prostate bounding box is predicted by a U-Net (TensorFlow) and the N4 fit is iterative,
so results vary slightly between CPU types, thread counts and BLAS back-ends. The committed
files are a **reference**, not a checksum target. They were produced on linux/arm64.

## What an integration test should assert

1. **Exit code** `0`, and the log ends with `N4 filtering completed!`.
2. **Files:** `N4_filtered/<patient>/<study>/t2_series/` contains 30 readable DICOM files with
   the same names as the input slices.
3. **Geometry and type:**

   | Property | Input | Expected output |
   | --- | --- | --- |
   | volume shape (slices, rows, cols) | `(30, 512, 512)` | `(30, 512, 512)` |
   | pixel type | `uint16` | `float32` |
   | value range | `[0, 558]` | about `[0, 736]` |
   | mean value | `156.5` | about `184.6` |

4. **The correction actually happened:** every voxel differs from the input, with a mean
   absolute difference of about `29` (a test may require `> 5`).
