# Deep Learning Noise Reduction (DLNR)

Reduces the noise of already noisy T2-weighted prostate MR images. See
[docs/README.md](docs/README.md) for the method, contacts and links.

Submitted to the EUCAIM toolbox following [tool_template](../../tool_template/README.md).

## Contents

```text
deep-learning-noise-reduction/
├── README.md
├── LICENSE
├── NOTICE
├── task_containers/
│   └── denoiser/
│       ├── dockerfile
│       └── app/            # denoiser.py, model code, weights (denoiser.h5), pyproject.toml, uv.lock
├── metadata/
│   └── FEM/
│       └── denoiser.cwl
├── docs/
│   └── README.md
└── test/
    └── example_input/
```

## Task container

| Item | Value |
| --- | --- |
| Harbor image | `harbor.eucaim.cancerimage.eu/processing-tools/deep-learning-noise-reduction:1.1` (the same image for FEM, Jobman and manual runs) |
| Base image | `python:3.9-slim` |
| Platform | `linux/amd64` |
| Entrypoint | `["python", "/denoiser/denoiser.py"]` (exec form, no `CMD`); the CWL `baseCommand` is the same |
| Environment | the virtual environment is activated through `ENV PATH`; `HOME` and the Keras/matplotlib caches point to `/tmp` |
| Runtime user | set by whoever starts the container (FEM, Jobman, or `docker run --user`); any UID works |

Build:

```bash
cd task_containers/denoiser
docker build --platform linux/amd64 -f dockerfile -t deep-learning-noise-reduction:1.1 .
```

Run by hand:

```bash
docker run --rm --user "$(id -u):$(id -g)" \
  -v "$PWD/test/example_input:/data/in:ro" \
  -v "$PWD/out:/data/out" \
  harbor.eucaim.cancerimage.eu/processing-tools/deep-learning-noise-reduction:1.1 \
  -i /data/in -o /data/out
```

## Input and output

| Option | Description |
| --- | --- |
| `-i`, `--input-dir` | Folder with the input NIfTI files |
| `-o`, `--output-dir` | Folder where the denoised NIfTI files are written, with the same file names |

## License

European Union Public Licence (EUPL) v1.2, see [LICENSE](LICENSE).
