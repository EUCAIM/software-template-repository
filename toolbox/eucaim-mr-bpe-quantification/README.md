# EUCAIM MR BPE Quantification Runtime Container

## Purpose

This package provides the **EUCAIM MR BPE Quantification** runtime container.

The container runs the Background Parenchymal Enhancement (BPE) inference workflow for the DCE breast MR series of a materialised EUCAIM FS dataset and writes the result files to the output directory passed via `--output`. The runtime is intended for execution by EUCAIM node tooling such as JobMan and FedManager.

The container image is available from the EUCAIM Harbor registry (see "Image").

## Tool identity

| Field | Value |
|---|---|
| Tool display name | EUCAIM MR BPE Quantification |
| Technical image name | eucaim-mr-bpe-quantification |
| Tool type | Processing tool |
| Version | 1.2.1 |
| Harbor project | processing-tools |
| Harbor image reference | harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1 |

## Intended use

This software is intended to execute the EUCAIM BPE inference workflow on DICOM input data within an approved EUCAIM node execution environment, such as JobMan or FedManager.

The container processes the DCE breast MR series listed in the imaging mandatory view of a EUCAIM FS dataset (or one DICOM study directory) and produces BPE result files, including the main output file:

```text
<output>/results.csv
```

> **For research use only.** This software is intended for research within the
> EUCAIM project. It is not intended for clinical use, including diagnosis or
> treatment decisions.

## Image

The image is available from Harbor:

```text
harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1
```

The image contains the BPE application code, required runtime dependencies and the embedded BPE model artifacts. It is used as provided and is not rebuilt by the execution platform.

## Runtime architecture

At runtime, the execution platform provides an input directory and an output directory and passes their paths via `--input` and `--output`. The paths are not fixed; `/input` and `/output` are used as examples throughout this document.

| Example path | Mode | Purpose |
|---|---|---|
| `/input` | read-only | Materialised EUCAIM FS dataset (`imaging_mandatory_view.csv` and `imaging_data/`) |
| `/output` | writable | Result directory; the main expected output is `results.csv` |

The runtime does not require external mounts for models or intermediate data.

The container needs a writable `/tmp` (e.g. a tmpfs when the root filesystem is read-only); by default, intermediate data are written there and discarded with the container.

## Container command

The base command is defined as exec-form `ENTRYPOINT` in the Dockerfile. No `CMD` and no entrypoint script are used; the runtime user is set by the caller.

```dockerfile
ENTRYPOINT ["/miniforge3/envs/omnilearn/bin/python", "-m", "bpe_app.app"]
```

The `baseCommand` in `metadata/FEM/eucaim-mr-bpe-task.cwl` is identical. Input and output paths are always passed as arguments:

```bash
/miniforge3/envs/omnilearn/bin/python -m bpe_app.app \
  --input <input_dir>/imaging_mandatory_view.csv \
  --output <output_dir> \
  --noregister
```

Invocation by the execution platforms:

- **FEM:** replaces the image entrypoint (`--entrypoint ""`), runs the container as the node's runtime user and executes the CWL `baseCommand` with the arguments built from the CWL inputs.
- **Jobman:** runs the image `ENTRYPOINT`; the arguments given after the `--` separator are appended.
- **Manual execution:** `docker run ... <image> --input <input_dir>/imaging_mandatory_view.csv --output <output_dir> --noregister` (see "Example runtime invocation").

The container is a non-interactive command-line tool. Running the image without arguments terminates with a usage error.

### Dockerfile and source code

The Dockerfile and the application source code are proprietary and are
therefore not included in this repository.

## Command-line parameters

| Parameter | Required | Default | Description |
|---|---:|---:|---|
| `--input` | Yes | none | Path of the imaging mandatory view of the EUCAIM FS dataset (e.g. `/input/imaging_mandatory_view.csv`) or of a single DICOM study directory, set by the caller. See "Inputs". |
| `--output` | Yes | none | Path of the writable output directory inside the container (set by the caller, e.g. `/output`). |
| `--noregister` | No | not set | Disables image registration. The documented EUCAIM runtime command uses this flag by default. |
| `--threshold` | No | `15` | Threshold for the definition of relative enhancement. Voxels with relative enhancement over this threshold are considered highlighted. |
| `--intermediate` | No | not set | Stores intermediate volumes, including Breast ROI and FGT, in the configured output directory. |
| `--useintermediate` | No | not set | Uses existing intermediate volumes, including Breast ROI and FGT, from the configured output directory to perform the BPE analysis. |

## Inputs

### Input

The input is passed via `--input`. Two forms are supported:

| `--input` points to | Mode | Identifiers in `results.csv` |
|---|---|---|
| Imaging mandatory view of a EUCAIM FS dataset, e.g. `/input/imaging_mandatory_view.csv` | EUCAIM FS mode (used by the FEM CWL) | `patient_id`, `study_uid`, `series_uid` from the view |
| Directory with the DICOM files of one DCE study | Single-study mode | Name of the input directory inside the container (e.g. `input`) |

The dataset directory should be mounted read-only. The tool reads the DICOM
files directly from this directory; it does not access any image server over
the network.

#### EUCAIM FS mode (Common Data Model and File Structure)

`--input` points to the imaging mandatory view of a materialised dataset in the
EUCAIM FS, as described in Step 3.1 of the WP6 Software Onboarding Guideline:

```text
<input>/
|-- clinical_data/ ...
|-- imaging_data/{patient_id}/{study_uid}/{series_uid}/*.dcm
`-- imaging_mandatory_view.csv
```

The view must contain the columns `patient_id`, `study_uid` and `series_uid`;
further columns are ignored. For every row, the tool reads the series from
`imaging_data/{patient_id}/{study_uid}/{series_uid}/` next to the view. Series
without DCE timepoints (DICOM TemporalPositionIdentifier 1 and 2), e.g. T2, DWI
or localizers, are skipped with a log message. `results.csv` contains one row
per processed DCE series with the identifiers from the view. If a listed series
directory contains no files, or none of the listed series is a DCE series, the
tool terminates with an explicit error. Clinical data are not evaluated.

#### Single-study mode

`--input` points to a directory with the DICOM files of one DCE study. The
directory is scanned recursively; the DCE series is selected via
TemporalPositionIdentifier, and non-DCE series and non-DICOM files are ignored.
If the DCE timepoints cannot be assigned to exactly one series, the tool
terminates with an explicit error. Patient, study and series identifiers in
`results.csv` are set to the input directory name as seen inside the container
(e.g. `input` for `/input`; the run script always uses `/input`).

## Outputs

### Output directory

The output directory is passed via `--output` (example: `/output`).

Expected main output file:

```text
<output>/results.csv
```

The output directory must be writable by the container process.

The columns of `results.csv` (identifiers, `HighlightedVolume`, `BPE%` and `Category`) are described in `README_HRC.md`.

When `--intermediate` is enabled, additional intermediate volumes such as Breast ROI and FGT are written to the output directory.

When `--useintermediate` is enabled, the runtime expects the required intermediate volumes to already exist in the output directory.

## Runtime requirements

### Hardware requirements

| Requirement | Value |
|---|---|
| Processor | CPU only. Linux x86_64 (amd64) required; the image is built for amd64 only. |
| GPU | Not required |
| Memory | Minimum 2 GB RAM (tested with the example case and `/tmp` as tmpfs); 4 GB RAM recommended for larger series. |
| Storage | About 15 GB free disk space: the image is about 7.2 GB, plus temporary space for the compressed download while pulling. Output data are small (a few KB per run). |

### Network requirements

The container does not require network access during runtime.

| Direction | Origin | Destination | Port | Required |
|---|---|---|---|---|
| Outgoing | Container | External services | None | No |
| Incoming | External services | Container | None | No |

The runtime does not start a network service and does not require inbound ports.

## Example runtime invocation

The container paths `/input` and `/output` in the following examples can be replaced by any other paths.

With Docker, `--user "$(id -u):$(id -g)"` runs the container as the calling user, so the output directory on the host is writable and the results belong to that user.

### Standard execution

```bash
docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v /path/to/input:/input:ro \
  -v /path/to/output:/output:rw \
  harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1 \
  --input /input/imaging_mandatory_view.csv \
  --output /output \
  --noregister
```

### Execution with custom relative enhancement threshold

```bash
docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v /path/to/input:/input:ro \
  -v /path/to/output:/output:rw \
  harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1 \
  --input /input/imaging_mandatory_view.csv \
  --output /output \
  --noregister \
  --threshold 20
```

### Store intermediate volumes in the output directory

```bash
docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v /path/to/input:/input:ro \
  -v /path/to/output:/output:rw \
  harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1 \
  --input /input/imaging_mandatory_view.csv \
  --output /output \
  --noregister \
  --intermediate
```

### Reuse intermediate volumes from the output directory

```bash
docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v /path/to/input:/input:ro \
  -v /path/to/output:/output:rw \
  harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1 \
  --input /input/imaging_mandatory_view.csv \
  --output /output \
  --noregister \
  --useintermediate
```

### Podman execution

```bash
podman run --rm \
  --userns=keep-id --passwd=false --user "$(id -u):$(id -g)" \
  -v /path/to/input:/input:ro \
  -v /path/to/output:/output:rw \
  harbor.eucaim.cancerimage.eu/processing-tools/eucaim-mr-bpe-quantification:1.2.1 \
  --input /input/imaging_mandatory_view.csv \
  --output /output \
  --noregister
```

The expected output is written to:

```text
/path/to/output/results.csv
```

## Termination signal handling

Termination signal handling is supported for SIGTERM and SIGINT.

The container uses a direct Python entrypoint, so termination signals from the container runtime are delivered to the BPE application process. The application installs handlers for SIGTERM and SIGINT, logs the received signal and exits with a controlled non-zero exit code.

SIGKILL cannot be handled by the application.

## Logging and log content

The application writes log messages to stdout/stderr (captured by the
container runtime / orchestrator, e.g. JobMan or Kubernetes). Log content is
expected to include pipeline stage progress, echoed CLI configuration,
termination signal handling and error messages.

**Statement on sensitive data:** The BPE application does not write DICOM
attributes such as `PatientName` or `PatientBirthDate`, or pixel data, to the
logs. Log and error messages may contain the pseudonymised identifiers from the
imaging mandatory view (`patient_id`, `study_uid`, `series_uid`) and input
paths, which include these identifiers.

## Metadata descriptor

The FEM metadata for platform integration is located in `metadata/FEM/`:

```text
metadata/FEM/eucaim-mr-bpe-task.cwl       FEM task
metadata/FEM/eucaim-mr-bpe-bundle.cwl     tool bundle
metadata/FEM/eucaim-mr-bpe-workflow.cwl   workflow describing the complete tool execution
```

## License and access scope

The `LICENSE.md` file in this folder defines the permitted use of this runtime artifact.

This runtime artifact is intended for restricted EUCAIM / project-internal use by authorized parties only.

The container image includes the BPE application code, runtime dependencies and embedded BPE model artifacts. The BPE model artifacts are not provided as separate external files and are not required as runtime mounts.

Copying, distribution, modification, reverse engineering, extraction of embedded model artifacts, or use outside the EUCAIM project are not permitted, except as expressly permitted in `LICENSE.md`.

## Maintainers

```text
Matute Flores, Jose Alejandro
Groth, Alexandra
```

For questions, use the EUCAIM Helpdesk (https://help.cancerimage.eu).
