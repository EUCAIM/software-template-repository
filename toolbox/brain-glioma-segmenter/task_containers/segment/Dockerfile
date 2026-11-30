# Stage 1: Download and unpack model weights once at build time
FROM aparida12/brats2025:gli-lite AS weights-downloader

USER root
COPY ./app/download_blobs.py /mlcube_project/download_blobs.py
COPY ./app/blobs_config.json /mlcube_project/blobs_config.json
COPY ./app/runner.py /mlcube_project/runner.py

RUN mkdir -p /input /output /mlcube_inferer/checkpoints && \
    python /mlcube_project/download_blobs.py --download-only && \
    chmod 777 /input /output && \
    chmod -R a+rX /project /mlcube_project /mlcube_inferer && \
    chmod 755 /mlcube_project/runner.py

# Stage 2: Final offline runtime image with weights split across smaller layers (<= 3.6 GB each)
FROM aparida12/brats2025:gli-lite

# EUCAIM Metadata Labels
LABEL org.opencontainers.image.title="Brain Glioma Segmenter"
LABEL org.opencontainers.image.description="Inference engine for Brain Glioma MRI Segmentation (BraTS 2025)"
LABEL org.opencontainers.image.authors="Biomedical Image Technologies (BIT-UPM) & Pediatric Accelerated Intelligence Lab (Children's National Hospital)"
LABEL org.opencontainers.image.source="https://github.com/BIT-UPM/EUCAIM/tree/main/brain_glioma_segmenter"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.version="2.0.0"
LABEL org.opencontainers.image.vendor="EUCAIM"

USER root
COPY ./app/download_blobs.py /mlcube_project/download_blobs.py
COPY ./app/blobs_config.json /mlcube_project/blobs_config.json
COPY ./app/runner.py /mlcube_project/runner.py

RUN mkdir -p /input /output /mlcube_inferer/checkpoints && \
    chmod 777 /input /output && \
    chmod -R a+rX /project /mlcube_project /mlcube_inferer && \
    chmod 755 /mlcube_project/runner.py

# Copy baked model checkpoints in separate layers so no single layer exceeds Harbor upload limits
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset233_BraTS_Naida/nnUNetTrainer__nnUNetPlans__3d_fullres_new /mlcube_inferer/checkpoints/Dataset233_BraTS_Naida/nnUNetTrainer__nnUNetPlans__3d_fullres_new
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset233_BraTS_Naida/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR_new /mlcube_inferer/checkpoints/Dataset233_BraTS_Naida/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR_new
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset233_BraTS_Naida/nnUNetTrainerBN_BS5_RBT_DS_BD_PS__nnUNetPlans__3d_fullres_BN_BS5_RBT_DS_BD_PS_new /mlcube_inferer/checkpoints/Dataset233_BraTS_Naida/nnUNetTrainerBN_BS5_RBT_DS_BD_PS__nnUNetPlans__3d_fullres_BN_BS5_RBT_DS_BD_PS_new
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset236_BraTS_GANs/nnUNetTrainer__nnUNetPlans__3d_fullres /mlcube_inferer/checkpoints/Dataset236_BraTS_GANs/nnUNetTrainer__nnUNetPlans__3d_fullres
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset236_BraTS_GANs/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR /mlcube_inferer/checkpoints/Dataset236_BraTS_GANs/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset236_BraTS_GANs/nnUNetTrainerBN_BS5_RBT_DS_BD_PS__nnUNetPlans__3d_fullres_BN_BS5_RBT_DS_BD_PS /mlcube_inferer/checkpoints/Dataset236_BraTS_GANs/nnUNetTrainerBN_BS5_RBT_DS_BD_PS__nnUNetPlans__3d_fullres_BN_BS5_RBT_DS_BD_PS
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset238_BraTS_rGANs/nnUNetTrainer__nnUNetPlans__3d_fullres /mlcube_inferer/checkpoints/Dataset238_BraTS_rGANs/nnUNetTrainer__nnUNetPlans__3d_fullres
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset238_BraTS_rGANs/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR /mlcube_inferer/checkpoints/Dataset238_BraTS_rGANs/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset238_BraTS_rGANs/nnUNetTrainerBN_BS5_RBT_DS_BD_PS__nnUNetPlans__3d_fullres_BN_BS5_RBT_DS_BD_PS /mlcube_inferer/checkpoints/Dataset238_BraTS_rGANs/nnUNetTrainerBN_BS5_RBT_DS_BD_PS__nnUNetPlans__3d_fullres_BN_BS5_RBT_DS_BD_PS
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset910_Glioma/nnUNetTrainer__nnUNetPlans__3d_fullres /mlcube_inferer/checkpoints/Dataset910_Glioma/nnUNetTrainer__nnUNetPlans__3d_fullres
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset910_Glioma/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR /mlcube_inferer/checkpoints/Dataset910_Glioma/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset911_Glioma_FAKE/nnUNetTrainer__nnUNetPlans__3d_fullres /mlcube_inferer/checkpoints/Dataset911_Glioma_FAKE/nnUNetTrainer__nnUNetPlans__3d_fullres
COPY --from=weights-downloader /mlcube_inferer/checkpoints/Dataset911_Glioma_FAKE/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR /mlcube_inferer/checkpoints/Dataset911_Glioma_FAKE/nnUNetTrainer_SwinUNETR__nnUNetPlans__3d_fullres_SwinUNETR
COPY --from=weights-downloader /mlcube_inferer/checkpoints/nnUNet/3d_fullres/Task910_Glioma /mlcube_inferer/checkpoints/nnUNet/3d_fullres/Task910_Glioma
COPY --from=weights-downloader /mlcube_inferer/checkpoints/nnUNet/3d_fullres/Task911_Glioma_FAKE /mlcube_inferer/checkpoints/nnUNet/3d_fullres/Task911_Glioma_FAKE

# Default non-root user for standalone runs (overridden by FEM at runtime)
RUN id -u appuser >/dev/null 2>&1 || useradd -m -u 1000 appuser
USER appuser

ENV LANG=C.UTF-8 \
    PYTHONPATH=/project:/mlcube_project \
    PYTHONUNBUFFERED=1 \
    HOME=/tmp \
    TORCH_HOME=/tmp/torch \
    MPLCONFIGDIR=/tmp/matplotlib \
    XDG_CACHE_HOME=/tmp/.cache \
    nnUNet_results=/mlcube_inferer/checkpoints \
    BRATS_TASK=GLI

ENTRYPOINT ["python", "/mlcube_project/runner.py"]
