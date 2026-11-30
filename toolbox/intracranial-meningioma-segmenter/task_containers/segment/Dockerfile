FROM aparida12/brats2025:men

# EUCAIM Metadata Labels
LABEL org.opencontainers.image.title="Intracranial Meningioma Segmenter"
LABEL org.opencontainers.image.description="Inference engine for Intracranial Meningioma MRI Segmentation (BraTS 2025)"
LABEL org.opencontainers.image.authors="Biomedical Image Technologies (BIT-UPM) & Pediatric Accelerated Intelligence Lab (Children's National Hospital)"
LABEL org.opencontainers.image.source="https://github.com/BIT-UPM/EUCAIM/tree/main/intercranial_meningioma_segmenter"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.version="2.0.0"
LABEL org.opencontainers.image.vendor="EUCAIM"

USER root
COPY ./app/runner.py /project/runner.py

# Prepare mount points and permissions for arbitrary non-root runtime UIDs
RUN mkdir -p /input /output && \
    chmod 777 /input /output && \
    chmod -R a+rX /project && \
    chmod 755 /project/runner.py

# Default non-root user for standalone runs (overridden by FEM at runtime)
RUN id -u appuser >/dev/null 2>&1 || useradd -m -u 1000 appuser
USER appuser

ENV LANG=C.UTF-8 \
    PYTHONPATH=/project \
    PYTHONUNBUFFERED=1 \
    HOME=/tmp \
    TORCH_HOME=/tmp/torch \
    MPLCONFIGDIR=/tmp/matplotlib \
    XDG_CACHE_HOME=/tmp/.cache \
    BRATS_TASK=MEN

ENTRYPOINT ["python", "/project/runner.py"]
