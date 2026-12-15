FROM ghcr.io/mamba-org/micromamba:2.10.0@sha256:e1476182cd40eb1f7c0cfae4adec9bfd78f3d7f05c61368306abfdc8939c1198

LABEL authors="Bozena Mika-Gospodorz, Regan Hayward" \
      description="Docker image containing all software requirements for the nf-core/dualrnaseq pipeline"

# Install the conda environment
COPY --chown=$MAMBA_USER:$MAMBA_USER environment.yml /tmp/environment.yml
COPY --chown=$MAMBA_USER:$MAMBA_USER condarc.yml /opt/conda/dualrnaseq-condarc.yml
RUN micromamba --rc-file /opt/conda/dualrnaseq-condarc.yml create --yes --strict-channel-priority -f /tmp/environment.yml && micromamba clean --all --yes

# Add conda installation dir to PATH (instead of doing 'conda activate')
ENV ENV_NAME=nf-core-dualrnaseq-2.0.0
ENV PATH=/opt/conda/envs/nf-core-dualrnaseq-2.0.0/bin:$PATH

# Reject incomplete runtime images before any Nextflow tasks are submitted.
RUN /bin/bash -eu -c 'for tool in ps bash awk sed grep gzip unzip sort cut tr wc head tail find xargs date tee python R java fastqc bbduk.sh cutadapt STAR salmon samtools gffread htseq-count multiqc; do command -v "$tool" >/dev/null; done; ps -eo pid >/dev/null'

# Dump the details of the installed packages to a file for posterity
RUN micromamba env export --name nf-core-dualrnaseq-2.0.0 > /opt/conda/nf-core-dualrnaseq-2.0.0.yml

# Instruct R processes to use these empty files instead of clashing with a local version
ENV R_PROFILE_USER=/opt/conda/.Rprofile R_ENVIRON_USER=/opt/conda/.Renviron
RUN touch /opt/conda/.Rprofile /opt/conda/.Renviron
