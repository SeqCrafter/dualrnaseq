# nf-core/dualrnaseq: Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 2.0.0 - Unreleased

### Changed

- Migrate the DSL1 workflow to explicit DSL2 process calls and reusable channels.
- Require Nextflow >=25.10.0; configure CI for 25.10.0 and latest verified stable 26.10.8 using the strict syntax parser.
- Refresh the checked-in analysis environment and container definition for modern tools and helper APIs.
- Build `nfcore/dualrnaseq:2.0.0` locally in CI rather than pulling or retagging an unrelated development image.
- Expand CI coverage across trimming, Salmon selective alignment, STAR/HTSeq, Salmon alignment-based quantification, combined analysis, and optional QC/statistics paths.
- Update GitHub Actions runtimes, release image tagging, and the `nf-core pipelines lint` command.
- Correct schema parameter names, numeric types, feature-list defaults, and invalid object defaults.
- Rename `--quantTranscriptomeBan` to `--quantTranscriptomeSAMoutput` (default `BanSingleEnd`), matching current STAR; the old parameter name and values are no longer accepted by STAR.

### Fixed

- Drop the removed FastQC `--noextract` flag (FastQC 0.13 does not extract by default), which made both FastQC processes fail.
- Fix an `IndentationError` in `bin/gff_to_fasta_transcriptome.py` that broke transcriptome creation.
- Guard the remote nf-core institutional-profile include with `NXF_OFFLINE`, as in the current nf-core template, instead of the try/catch form the strict config parser rejects.

### Migration notes

- Existing DSL1 work directories are not guaranteed to resume under DSL2; use a new work/output directory for the first migrated analysis.
- The 2.0.0 image is not assumed available from a registry. Build the checked-in Dockerfile before using `-profile docker`, or use `-profile conda`.
- Verified locally on 2026-12-15 with Nextflow 26.10.8 and Java 21: `nextflow run dualrnaseq/ -profile test,conda` completed successfully from a clean work directory (55 tasks), as did the combined STAR/HTSeq/Salmon alignment-based and Cutadapt variants with Conda. Container builds and full nf-core template/lint compliance remain unverified locally.
- Migration references: [DSL1 to DSL2](https://nextflow.io/docs/latest/migrations/dsl1.html), [Nextflow 26.04 strict syntax changes](https://nextflow.io/docs/latest/migrations/26-04.html), and [current nf-core pipeline specifications](https://nf-co.re/docs/specifications/pipelines/overview).

## 1.0.0 - Tarnica

**Release date:** 2021-02-11

**Release name:** Tarnica is a peak in the Bieszczady Mountains in southern Poland

**Description:** Initial release of nf-core/dualrnaseq, created with the [nf-core](https://nf-co.re/) template.
