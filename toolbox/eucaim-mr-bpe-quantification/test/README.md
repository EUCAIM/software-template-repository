# Integration test data

This folder contains one small, public test case for the integration test of
the EUCAIM MR BPE Quantification task.

## Layout

```text
test/
├── example_input/                      # dataset root (mounted read-only)
│   ├── imaging_mandatory_view.csv      # value for --input; patient_id, study_uid, series_uid
│   └── imaging_data/
│       └── ACRIN-Contralateral-Breast-MR-026/
│           └── <study_uid>/
│               └── <series_uid>/       # 145 DICOM files (DCE, 5 timepoints x 29 slices)
└── example_output/
    ├── results.csv                     # expected output
    └── description.md                  # what to check
```

The input follows the EUCAIM FS layout
(`imaging_data/{patient_id}/{study_uid}/{series_uid}/` next to the imaging
mandatory view). The test case contains imaging data only; the tool does not
read `clinical_data/`.

Note: the full file paths exceed 260 characters. On Windows, enable long path
support (`git config core.longpaths true`) before cloning or checking out.

## Running the test

```bash
mkdir -p /tmp/bpe_test_output
docker run --rm \
  --user "$(id -u):$(id -g)" \
  --network none \
  -v "$PWD/test/example_input:/data/input:ro" \
  -v "/tmp/bpe_test_output:/data/output" \
  harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1 \
  --input /data/input/imaging_mandatory_view.csv --output /data/output --noregister
```

This corresponds to the FEM task, which passes
`--input <input_dir>/imaging_mandatory_view.csv`.

## Acceptance criteria

The acceptance criteria are described in `example_output/description.md`.

## Data source and licence

The DICOM data were taken from the public TCIA collection
ACRIN-Contralateral-Breast-MR and are licensed under CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). The files were reorganised
into the EUCAIM FS layout; no pixel data or DICOM attributes were modified.

- Data: Kinahan, P., Muzi, M., Bialecki, B., Herman, B., & Coombs, L. (2021).
  ACRIN-Contralateral-Breast-MR (ACRIN 6667) [Data set]. The Cancer Imaging
  Archive. https://doi.org/10.7937/Q1EE-J082
- Publication: Lehman, C. D. et al. (2007). MRI Evaluation of the
  Contralateral Breast in Women with Recently Diagnosed Breast Cancer.
  N Engl J Med 356(13), 1295–1303. https://doi.org/10.1056/nejmoa065447
- TCIA: Clark, K. et al. (2013). The Cancer Imaging Archive (TCIA):
  Maintaining and Operating a Public Information Repository. J Digit Imaging
  26(6), 1045–1057. https://doi.org/10.1007/s10278-013-9622-7

Use of the data is subject to the TCIA Data Usage Policy
(https://www.cancerimagingarchive.net/data-usage-policies-and-restrictions/).
