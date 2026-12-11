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
└── <patient>/<study>/t2_series/   30 *.dcm (same file names as the input)
```

The output mirrors the input's `<patient>/<study>/<series>` structure directly under the
output directory.

## Reproducing

The output was produced with the **fat-based** method (`-f`, CWL input `fat_based: true`).
One method must be selected: with none of `-f` / `-m` / `-p` the tool exits with an error.

```bash
docker run --rm --user "$(id -u):$(id -g)" \
  -v "$PWD/test/example_input:/data/in:ro" \
  -v "$PWD/test/example_output:/data/out" \
  harbor.eucaim.cancerimage.eu/processing-tools/bio_intensity_norm:1.8 \
  /data/in /data/out -f
```

## Not bit-for-bit deterministic

The tissue regions are found with a U-Net (TensorFlow), so results vary slightly between CPU
types, thread counts and BLAS back-ends. The committed files are a **reference**, not a
checksum target. They were produced on linux/arm64.

## What an integration test should assert

1. **Exit code** `0`, and the log contains `Apply fat-based normalization.` and
   `Normalization completed.`
2. **Files:** `<patient>/<study>/t2_series/` contains 30 readable DICOM files with the same
   names as the input slices.
3. **Geometry and type:**

   | Property | Input | Expected output |
   | --- | --- | --- |
   | volume shape (slices, rows, cols) | `(30, 512, 512)` | `(30, 512, 512)` |
   | pixel type | `uint16` | `float32` |
   | value range | `[0, 558]` | about `[-6.2, 9.8]` |
   | mean value | `156.5` | about `-2.2` |

4. **The normalization actually happened:** the output is on a standardized scale (values of
   a few units, some negative), not the raw `uint16` intensities.
