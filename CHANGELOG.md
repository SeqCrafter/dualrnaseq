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

### Migration notes

- Existing DSL1 work directories are not guaranteed to resume under DSL2; use a new work/output directory for the first migrated analysis.
- The 2.0.0 image is not assumed available from a registry. Build the checked-in Dockerfile before using `-profile docker`, or use `-profile conda`.
- No local tests, container build, or Conda solve was run. Runtime compatibility and full nf-core template/lint compliance remain unverified until CI and representative analyses succeed.
- Migration references: [DSL1 to DSL2](https://nextflow.io/docs/latest/migrations/dsl1.html), [Nextflow 26.04 strict syntax changes](https://nextflow.io/docs/latest/migrations/26-04.html), and [current nf-core pipeline specifications](https://nf-co.re/docs/specifications/pipelines/overview).

## 1.0.0 - Tarnica

**Release date:** 2021-02-11

**Release name:** Tarnica is a peak in the Bieszczady Mountains in southern Poland

**Description:** Initial release of nf-core/dualrnaseq, created with the [nf-core](https://nf-co.re/) template.
