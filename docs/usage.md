# nf-core/dualrnaseq: Running the pipeline

## Table of contents

1. [Running the pipeline](#1-running-the-pipeline)
   * [Quick start](#11-quick-start)
   * [Basic run](#12-basic-run)
   * [Updating the pipeline](#13-updating-the-pipeline)
   * [Reproducibility](#14-reproducibility)
2. [Configuration profile](#2-configuration-profile)
3. [Input sequence reads](#3-input-sequence-reads)
4. [Reference genomes and annotation](#4-reference-genomes-and-annotation)
   * [Genomes](#41-genomes)
   * [Annotation](#42-annotation)
5. [Trimming reads and adapters](#5-trimming-reads-and-adapters)
   * [Cutadapt](#51-cutadapt)
   * [BBDuk](#52-bbduk)
6. [Read mapping and quantification](#6-read-mapping-and-quantification)
   * [Salmon - Selective alignment](#61-salmon---selective-alignment)
   * [Salmon - quantification in alignment-based mode](#62-salmon---quantification-in-alignment-based-mode)
   * [STAR - alignment-based genome mapping + quantification with HTSeq](#63-star---alignment-based-genome-mapping-+-feature-counting-with-HTSeq)
7. [Mapping statistics](#7-mapping-statistics)
8. [Example usage](#8-example-usage)
9. [Output files](#9-output-files)
10. [Job resources](#10-job-resources-and-submission)

## 1. Running the pipeline

### 1.1 Quick Start

i. Install [Nextflow](https://nextflow.io/docs/latest/install.html) >=25.10.0 with Java >=17. The latest stable release verified on 2026-12-14 is 26.10.8. CI explicitly uses `NXF_SYNTAX_PARSER=v2` for both versions.

ii. Install [Docker](https://docs.docker.com/engine/install/) and build the analysis image from this checkout. The `nfcore/dualrnaseq:2.0.0` tag is not assumed published on Docker Hub.

iii. From the checked-out pipeline root, build the image and run the minimal dataset:

```bash
docker build -t nfcore/dualrnaseq:2.0.0 .
nextflow run . -profile test,docker -with-docker nfcore/dualrnaseq:2.0.0
```

> Please check [nf-core/configs](https://github.com/nf-core/configs#documentation) to see if a custom config file to run nf-core pipelines already exists for your Institute. If so, you can simply use `-profile <institute>` in your command. This will enable either `docker` or `singularity` and set the appropriate execution settings for your local compute environment.

Alternatively, install Conda and use `nextflow run . -profile test,conda`; Nextflow resolves the checked-in `environment.yml`. On 2026-12-15, `nextflow run dualrnaseq/ -profile test,conda` completed successfully from a clean work directory with Nextflow 26.10.8 and Java 21 (55 tasks), and the combined STAR/HTSeq/Salmon alignment-based and Cutadapt variants also completed locally with Conda. Container builds have not been verified locally. Singularity and Apptainer require a built SIF as described below; Podman requires an image in its own store or an available registry. A local Docker tag does not establish registry availability.

For Singularity without Docker, build a Linux-64 SIF directly from the checked-in definition. Run the build from the pipeline root so `%files` can locate `environment.yml` and `condarc.yml`:

```bash
cd dualrnaseq
singularity build --fakeroot dualrnaseq-2.0.0.sif Singularity.def
cd ..
nextflow run dualrnaseq/ -profile test,singularity
```

The `singularity` and `apptainer` profiles use `dualrnaseq-2.0.0.sif` in the pipeline directory, not an unpublished Docker Hub tag. Apptainer users can replace `singularity` with `apptainer` in the build command. Building requires network access and configured unprivileged/fakeroot support; otherwise ask the administrator to build it with root privileges. This builds the analysis dependencies; it does not execute the pipeline. No SIF build has been verified locally.

After changes to `environment.yml` or the image definition, rebuild to a new SIF filename and override the image path so an old image cannot be reused accidentally:

```bash
cd dualrnaseq
singularity build --fakeroot dualrnaseq-runtime-fixed.sif Singularity.def
cd ..
singularity exec dualrnaseq/dualrnaseq-runtime-fixed.sif ps -eo pid,comm
nextflow run dualrnaseq/ -profile test,singularity -with-singularity "$PWD/dualrnaseq/dualrnaseq-runtime-fixed.sif"
```

The environment explicitly includes `procps-ng` for Nextflow's `ps`-based task metrics and the shell utilities used by bundled helpers. Both image recipes check these commands during the build and fail if any are missing. Installing `ps` only on the host, or disabling reports to hide the missing command, does not repair an incomplete image.

Docker and Singularity builds explicitly load `condarc.yml`, which maps both `conda-forge` and `bioconda` (including `channel::package` pins) to `https://mirrors.cernet.edu.cn/anaconda/cloud`. The `/anaconda/archive/` directory provides installer downloads, not package channels. Connection/read timeouts and retries are increased without disabling TLS verification. Edit the two `custom_channels` base URLs to select another mirror, or use `https://conda.anaconda.org` to restore upstream channels. Mirrors may lag behind upstream package versions or metadata; mirror availability and package synchronization are not verified locally. This configuration does not proxy the GHCR base image or Nextflow test-data downloads. For a standalone Conda installation, load it using `CONDARC="$PWD/condarc.yml" conda env create -f environment.yml`.

To use an image built elsewhere, override the default with an absolute path:

```bash
nextflow run dualrnaseq/ -profile test,singularity -with-singularity /absolute/path/dualrnaseq-2.0.0.sif
```

`MANIFEST_UNKNOWN` / HTTP 404 means the registry tag does not exist; increasing `singularity.pullTimeout` cannot fix it. Do not substitute the old 1.0.0 image, which contains the obsolete dependencies. Repeated runs overwrite execution report, timeline, trace, and DAG files in `pipeline_info`; use separate output directories to retain reports from different runs.

Dependencies are pinned to stable versions available on 2026-12-14, with compatibility constraints for the shared Linux-64 environment. STAR 2.7.11b requires HTSlib 1.24, so Samtools 1.24 and BBMap 40.05 are retained instead of incompatible Samtools 1.25 / BBMap 40.07. Bioconductor packages require R 4.5; the pinned R 4.5.3 build avoids a libdeflate conflict with PySAM. These are deliberate exceptions to globally newest packages, not a verified Conda lockfile.

iv. Start running your own analysis!

```bash
nextflow run . -profile docker --input '*_R{1,2}.fastq.gz' --genome_host GRCh38 --genome_pathogen SL1344 --run_salmon_selective_alignment --libtype ISF
```

To see all of the available parameters when running the pipeline, click [here](parameters.md), or [here](https://nf-co.re/launch) for a interactive web-based tool.

### 1.2 Basic run

Once ready, a basic command for running the pipeline would be the following:

```bash
nextflow run . -profile docker \
--input "/folder_to_reads/*_R{1,2}.fq.gz" \
--fasta_host host.fa --fasta_pathogen pathogen.fa \
--gff_host host.gff --gff_pathogen pathogen.gff \
--run_star --outdir results
```

This will launch the pipeline with the `docker` configuration profile. Click [here](#https://nf-co.re/usage/configuration), or see [below](#2-configuration-profile) for more information about profiles.
It takes all compressed .fq files in the specified folder and will map the reads (using STAR) to the supplied host and pathogen genomes.

Note that the pipeline will create the following files in your working directory:

```bash
work            # Directory containing the nextflow working files
results         # Finished results (configurable, see below)
.nextflow_log   # Log file from Nextflow
# Other nextflow hidden files, eg. history of pipeline runs and logs.
```

### 1.3 Updating the pipeline

For this migration, use the checked-out source and rebuild the image after software environment changes. The commands below describe upstream release use and do not imply that version 2.0.0 or its image has been published.

When you run the above command, Nextflow automatically pulls the pipeline code from GitHub and stores it as a cached version. Subsequent runs will use the cached version if available - even if the pipeline has since been updated. To make sure that you're running the latest version, make sure that you regularly run this command so the cached version is the most recent:

```bash
nextflow pull nf-core/dualrnaseq
```

### 1.4 Reproducibility

The DSL2 migration changes task wiring and cache identities. Do not assume `-resume` can reuse DSL1 tasks; start with new work and output directories. Record the source commit, Nextflow version, resolved environment, and reference versions. Current nf-core template/lint compliance is not claimed without a successful `nf-core pipelines lint` run.

See the official [DSL1 migration guide](https://nextflow.io/docs/latest/migrations/dsl1.html), [26.04 migration notes](https://nextflow.io/docs/latest/migrations/26-04.html), and [nf-core specifications](https://nf-co.re/docs/specifications/pipelines/overview).

It's a good idea to specify a pipeline version when running on your data. This will ensure results can be reproduced more easily, and can be easily referenced or referred to, particularly when multiple versions are available. If a version number was't strictly defined in a previous run, it can be found in the various reports in the `results` directory.

To find the latest version number, go to the [nf-core/dualrnaseq releases page](https://github.com/nf-core/dualrnaseq/releases) - which will be a numeric value (eg. `1.3.1`). Then specify this when running the pipeline with `-r` (one hyphen) - eg. `nextflow run -r 1.3.1 nf-core/dualrnaseq/main.nf`.

## 2. Configuration profile

## Core Nextflow arguments

**`-profile`**
Use this parameter to choose a configuration profile, which can define specific presets for different compute environments.
Several generic profiles are bundled with the pipeline, instructing it to use software packaged within different container-based objects (Docker, Singularity, Conda) - see below.

> We highly recommend the use of Docker or Singularity containers for full pipeline reproducibility, however when this is not possible, Conda is also supported.

The pipeline also dynamically loads configurations from [https://github.com/nf-core/configs](https://github.com/nf-core/configs) when it runs, making multiple config profiles for various institutional clusters available at run time. For more information and to see if your system is available in these configs, please see the [nf-core/configs documentation](https://github.com/nf-core/configs#documentation).

For offline runs or when institutional profiles are not needed, pass `--custom_config_base false` to skip this remote include.

Multiple profiles can be loaded, for example `-profile test,docker`. Under the strict syntax parser, they are applied in the supplied order, so later profiles can overwrite earlier settings.

If `-profile` is not specified, the pipeline will run locally and expect all software to be installed and available on the `PATH`. This is _not_ recommended.

The pipeline includes Docker, Singularity, Apptainer, Podman, Conda and test profiles. The following container instructions assume you have built the image locally or supplied an actually published replacement:

* `docker`
  * A generic configuration profile to be used with [Docker](https://docker.com/)
   * Uses the locally built `nfcore/dualrnaseq:2.0.0` image; build it as described above first.
* `singularity`
  * A generic configuration profile to be used with [Singularity](https://sylabs.io/docs/)
   * Uses `dualrnaseq-2.0.0.sif` in the pipeline directory, built with `Singularity.def`; override with `-with-singularity /path/to/dualrnaseq.sif` if needed.
* `apptainer`
   * A generic profile for [Apptainer](https://apptainer.org/).
   * Uses the same locally built SIF; override with `-with-apptainer /path/to/dualrnaseq.sif` if needed.
* `podman`
  * A generic configuration profile to be used with [Podman](https://podman.io/)
   * Requires the image in Podman's own image store or an available registry; Docker's local store is not shared automatically.
* `conda`
  * Please only use Conda as a last resort i.e. when it's not possible to run the pipeline with Docker, Singularity or Podman.
  * A generic configuration profile to be used with [Conda](https://conda.io/docs/)
  * Pulls most software from [Bioconda](https://bioconda.github.io/)
* `test`
  * A profile with a complete configuration for automated testing
  * Includes links to test data, requiring no other parameters

### `-resume`

Specify this when restarting a pipeline. Nextflow will used cached results from any pipeline steps where the inputs are the same, continuing from where it got to previously.

You can also supply a run name to resume a specific run: `-resume [run-name]`. Use the `nextflow log` command to show previous run names.

### `-c`

Specify the path to a specific config file (this is a core Nextflow command). See the [nf-core website documentation](https://nf-co.re/usage/configuration) for more information.

#### Custom resource requests

Each step in the pipeline has a default set of requirements for number of CPUs, memory and time. For most of the steps in the pipeline, if the job exits with an error code of `143` (exceeded requested resources) it will automatically resubmit with higher requests (2 x original, then 3 x original). If it still fails after three times then the pipeline is stopped.

Whilst these default requirements will hopefully work for most people with most data, you may find that you want to customise the compute resources that the pipeline requests. You can do this by creating a custom config file. For example, to give the workflow process `star` 32GB of memory, you could use the following config:

```nextflow
process {
  withName: star {
    memory = 32.GB
  }
}
```

See the main [Nextflow documentation](https://www.nextflow.io/docs/latest/config.html) for more information.

If you are likely to be running `nf-core` pipelines regularly it may be a good idea to request that your custom config file is uploaded to the `nf-core/configs` git repository. Before you do this please can you test that the config file works with your pipeline of choice using the `-c` parameter (see definition above). You can then create a pull request to the `nf-core/configs` repository with the addition of your config file, associated documentation file (see examples in [`nf-core/configs/docs`](https://github.com/nf-core/configs/tree/master/docs)), and amending [`nfcore_custom.config`](https://github.com/nf-core/configs/blob/master/nfcore_custom.config) to include your custom profile.

If you have any questions or issues please send us a message on [Slack](https://nf-co.re/join/slack) on the [`#configs` channel](https://nfcore.slack.com/channels/configs).

### Running in the background

Nextflow handles job submissions and supervises the running jobs. The Nextflow process must run until the pipeline is finished.

The Nextflow `-bg` flag launches Nextflow in the background, detached from your terminal so that the workflow does not stop if you log out of your session. The logs are saved to a file.

Alternatively, you can use `screen` / `tmux` or similar tool to create a detached session which you can log back into at a later time.
Some HPC setups also allow you to run nextflow within a cluster job submitted your job scheduler (from where it submits more jobs).

#### Nextflow memory requirements

In some cases, the Nextflow Java virtual machines can start to request a large amount of memory.
We recommend adding the following line to your environment to limit this (typically in `~/.bashrc` or `~./bash_profile`):

```bash
NXF_OPTS='-Xms1g -Xmx4g'
```

## 3. Input sequence reads

`--input`

Input files can be read as either uncompressed or compressed (gzip) fasta or fastq files. They should be named descriptively without spaces and special characters (such as : and @), with the corresponding replicate (if any) denoted with a capital `R` or lower case `r`, and read number `1` or `2` appended at the end. The best practise for this pipeline is to use underscores to separate different experimental conditions, for example:

| Paired-end | Single-end |
| --- | --- |
| Host_pathogen_mock_10h_R1_1.fq | Host_pathogen_mock_10h_r1.fq |
| Host_pathogen_mock_10h_R1_2.fq | Host_pathogen_mock_10h_r2.fq |
| Host_pathogen_mock_10h_R2_1.fq | Host_pathogen_mock_10h_r3.fq |
| Host_pathogen_mock_10h_R2_2.fq | Host_pathogen_MOI_1_10h_R1.fq |
| Host_pathogen_mock_10h_R3_1.fq | Host_pathogen_MOI_1_10h_R2.fq |
| Host_pathogen_mock_10h_R3_2.fq | Host_pathogen_MOI_1_10h_R3.fq |
| Host_pathogen_MOI_1_10h_r1_1.fq |  |
| Host_pathogen_MOI_1_10h_r1_2.fq |  |
| Host_pathogen_MOI_1_10h_r2_1.fq |  |
| Host_pathogen_MOI_1_10h_r2_2.fq |  |
| Host_pathogen_MOI_1_10h_r3_1.fq |  |
| Host_pathogen_MOI_1_10h_r3_2.fq |  |

Once correctly named, instead of typing all files, the folder containing these files can be specified, such as `--input "folder_to_files/*.fq.gz"`. Or, for paired-end `--input "folder_to_files/*{1,2}.fastq.gz"`

Please note the following requirements:

1. The path must be enclosed in quotes
2. The path must have at least one `*` wildcard character
3. When using the pipeline with paired end data, the path must use `{1,2}` notation to specify read pairs.

If left unspecified, a default pattern is used: `data/*{1,2}.fastq.gz`

### Additional parameters

The following two parameters are associated with the sequencing library type. Their defaults are shown below, but should be changed to the experiment-specific values.

`--single_end = false`

`--stranded = "yes"`

By default, the pipeline expects paired-end data. If you have single-end data, you need to specify `--single_end` on the command line when launched.

> Note: it is not possible to run a mixture of single-end and paired-end files in one run.

## 4. Reference genomes and annotation

### 4.1 Genomes

The main goal of Dual RNA-seq is simultaneous profiling of host and pathogen gene expression. Thus, the pipeline requires references for each of the organisms.

These parameters can be used in two ways:

#### A) Using a configuration file

You can create your own configuration file with sets of reference files and save it to this file which is read each time the pipeline is run: `...conf/genomes.config`

If using a custom genome configuration file, skip the bundled references with `--genomes_ignore` and load your file using `-c custom_genomes.config`.

> See the [Nextflow documentation](https://www.nextflow.io/docs/latest/config.html) and [Reference genomes](https://nf-co.re/usage/reference_genomes) for instructions.

The syntax for this reference file follows this syntax:

```nextflow
params {
  genomes {
    'GRCh38' {
      fasta_host  = '<path to the genome fasta file>'
      gff_host = '<path to the genome annotation file>'
      gff_host_tRNA = '<path to the tRNA annotation file>' // Optional
      transcriptome_host = '<path to the transcriptome fasta file>' // Optional
             }
    'SL1344' {
      fasta_pathogen  = '<path to the genome fasta file>'
      gff_pathogen = '<path to the genome gff annotation file>'
      transcriptome_pathogen = '<path to the transcriptome fasta file>' // Optional
             }
          }
        // Default genomes (optional). Ignored if --genome_host 'OTHER-GENOME' and --genome_pathogen 'OTHER-GENOME' specified on command line
      genome_host = 'GRCh38'
      genome_pathogen = 'SL1344'
        }
```

Defining default genomes in your configuration file is optional. You can specify the references using the following flags on command line:

`--genome_pathogen SL1344`

`--genome_host GRCh38`

> Any number of additional genomes can be added to this file and specified through either `--genome_host` or `--genome_pathogen`.

If using your own custom genome file, you will also need to include either the following line, or something similar in your `nextflow.config` file to make sure the information is being read when the pipeline runs.

```bash
includeConfig 'conf/custom_genomes.config'
```

Note:

* The transcriptome fasta file is created by default in the pipeline using the provided genome and annotation files. If you already have one, you can specify it here as shown above, and through the parameter ```--read_transcriptome_fasta_host_from_file``` or
```--read_transcriptome_fasta_pathogen_from_file```

* If `gff_host_tRNA` file is provided, the pipeline combines the files from `gff_host` and `gff_host_tRNA` to create a single host gff file.

* You don't have to specify the path to the host and pathogen transcriptomes in your conf/genomes.config file, as all transcriptome-based files are created automatically if needed.

#### B) Using pipeline-specific parameters

If preferred, you can specify each parameter manually and link to appropriate files. Reference and annotation files (`fasta` and `GFF3`) can be compressed (`.gz` or `.zip`) or uncompressed.

Host:

`--fasta_host` "path to file"

`--gff_host` "path to file"

`--gff_host_tRNA` "path to file"

`--read_transcriptome_fasta_host_from_file`

`--transcriptome_host` "path to file"

Pathogen:

`--fasta_pathogen` "path to file"

`--gff_pathogen` "path to file"

`--read_transcriptome_fasta_pathogen_from_file`

`--transcriptome_pathogen` "path to file"

> Note: Since many dual RNA-seq experiments are likely to use pathogen-based references that have to be manually downloaded. We recommend adding a new entry to the `genomes.conf` file as depicted [above](#4-reference-genomes-and-annotation), or through specific parameters of `--fasta_pathogen` and `--gff_pathogen`.

##### Host tRNA

We have specified this parameter for users familiar with the [Gencode gene annotations](https://www.gencodegenes.org/). Their annotative files include lncRNAs, snoRNAs, rRNAs and other non-coding genes except tRNAs. tRNAs are available in another gff file (predicted tRNA genes). The tRNA gff file looks a little different than the main annotation file, so we don't recommend adding different GFF files in its place.

##### Warning! The nf-core/dualrnaseq pipeline does not support iGenomes

Many nf-core pipelines provide an option to use iGenomes [Reference genomes](https://nf-co.re/usage/reference_genomes). However, the nf-core/dualrnaseq pipeline does not support this functionality. Thie pipeline requires GFF files and not GTF files.

### 4.2 Annotation

Host-based annotations are generally more uniform in design than pathogen annotations, where different terms for the same feature are often used. For example, in Human annotation files, main features are defined as genes, transcripts and exons, and associated with gene_id, transcript_id and other uniform identifiers. When extracting features, this uniform naming convention makes this straight forward. However, bacterial naming conventions are less uniform. Names for features include genes, CDS, ID, Name, locus_tag amongst others.

We have defined four parameters for both the host and pathogen to account for these differences in conventions - and should be modified when needed.
Default values are shown below:

Host:

`--gene_attribute_gff_to_create_transcriptome_host "transcript_id"`
  
`--gene_feature_gff_to_create_transcriptome_host "[exon, tRNA]"`
  
`--gene_feature_gff_to_quantify_host "[exon, tRNA]"`
  
`--host_gff_attribute "gene_id"`
  
Pathogen:

`--gene_attribute_gff_to_create_transcriptome_pathogen "locus_tag"`
  
`--gene_feature_gff_to_create_transcriptome_pathogen "[gene, sRNA, tRNA, rRNA]"`
  
`--gene_feature_gff_to_quantify_pathogen "[gene, sRNA, tRNA, rRNA]"`

`--pathogen_gff_attribute "locus_tag"`

#### Features within pathogen annotation files

As previously mentioned, bacterial annotative files can be challenging to work with due to non-uniformity. We find that summarising the contents of the GFF can help to identify which features you may want to examine. The following bash script can do this easily:

```bash
awk -F '\t' '{print $3}' file.gff3 | sort | uniq -c
```

## 5. Trimming reads and adapters

By default, trimming and adapter removal is not run. To run either tool, you will need to specify either `run_cutadapt` or `run_bbduk` during run time.

For convenience, two software options are provided to remove low quality reads and adapters:

### 5.1 Cutadapt

Cutadapt is best suited when the library preparation steps and adapter types are known. By default, parameters are set up to remove TruSeq adaptors and with a quality cutoff of 10 (from the 3' end). For the full list of parameters, click [here](parameters.md#-Cutadapt)

### 5.2 BBDuk

The advantage of using BBDuk is that no prior knowledge of library preparation steps are needed. There is a file stored within the pipeline (`$projectDir/assets/adapters.fa`) containing common adapter types, from which BBDuk will search through and remove. This is extremely useful when analysing data from public repositories when minimal background has been given. For the full list of parameters, click [here](parameters.md#-BBDuk)

## 6. Read mapping and quantification

The nf-core/dualrnaseq pipeline provides three strategies to map and quantify your dual RNA-seq data.

1) The first approach **Salmon with Selective alignment**, performs mapping using the Selective alignment algorithm which quantifies the reads. `--run_salmon_selective_alignment`

2) The second approach **Salmon with alignment-based mode**, utilizes aligned reads from STAR to quantify input reads. `--run_salmon_alignment_based_mode`

3) The third strategy utilises alignment-based mapping executed with **STAR**, counting uniquely aligned reads with **HTSeq**. `--run_star` and `--run_htseq_uniquely_mapped`

### 6.1 Salmon - selective alignment

Salmon is a transcriptome-based mapping tool that performs both mapping and quantification. In the first phase it performs indexing of reference transcripts (pathogen transcripts are defined as gene or CDS features), where a chimeric transcriptome of host and pathogen files is created. During this step, coordinates of gene features are also extracted from the host and pathogen annotation files.
To avoid spurious mapping of reads that originate from unannotated locus to sequences similar to annotated transcripts, a decoy-aware transcriptome is created and incorporated into the index. In the pipeline, decoy sequences are created from only the host genome (please see our paper for more information *paper coming soon*).

> Note: **Selective alignment** is an improvement to the original alignment-free approach (also called quasi-mapping). In Selective-alignment, the best transcript for a read from a set of mappings is selected based on the alignment-based score instead of the longest exact match - which increases accuracy. See [`Salmon documentation`](https://salmon.readthedocs.io/en/latest/salmon.html) for more information.

To summarize transcript-level estimates obtained with Salmon into gene-level abundance estimates, the nf-core/dualrnaseq pipeline uses [`Tximport.`](https://bioconductor.org/packages/devel/bioc/vignettes/tximport/inst/doc/tximport.html)

### 6.2 Salmon - quantification in alignment-based mode

In this [mode](https://salmon.readthedocs.io/en/latest/salmon.html#quantifying-in-alignment-based-mode), Salmon performs quantification utilising an aligned BAM file. In this pipeline, the alignment file is generated with STAR. The first step involves creating an index of a chimeric genome (created from the host and pathogen genome files). Next, STAR performs an alignment, but for the purpose of Salmon (it generates alignments translated into transcript coordinates). To learn more on this behavior, please see `Output in transcript coordinates` from the [`STAR documentation.`](https://physiology.med.cornell.edu/faculty/skrabanek/lab/angsd/lecture_notes/STARmanual.pdf)

> Note: there are numerous STAR-based flags that can be modified within the pipeline - which can be viewed [here](parameters.md).
> Salmon performs quantification based on a reference transcriptome. It is recommended to allow the pipeline to create a transcriptome using the provided genome (fasta) and annotative (gff) files.
> When quantifying alignments, the parameters `--libtype` and `--incompatPrior` should be adjusted as required.

Gene-level estimates are obtained using [`Tximport.`](https://bioconductor.org/packages/devel/bioc/vignettes/tximport/inst/doc/tximport.html)

### 6.3 STAR - alignment-based genome mapping + feature counting with HTSeq

STAR is a splice-aware alignment tool which aligns reads to a reference genome. In this pipeline, STAR generates a chimeric genome index (combining host and pathogen genomes), then identifies and maps spliced alignments across splice junctions.
If using this method, the following three parameters (or links in a genome configuration file) are required: `--genome_host`, `--genome_pathogen` and `--gff_host`.

Users have the option to only run STAR if desired. If also running HTSeq-count, you will need to pass `--run_htseq_uniquely_mapped`.

To quantify uniquely mapped host and pathogen reads, the pipeline uses HTSeq-count. In addition to the host gff, other parameters must be specified including `--gff_pathogen`, `--gene_feature_gff_to_quantify_host`, `--host_gff_attribute`, `--gene_feature_gff_to_quantify_pathogen` and `--pathogen_gff_attribute`.

## 7. Mapping statistics

To summarise the mapping statistics including total mapped reads, unmapped reads, host-specific and pathogen-specific mapped reads, add the following parameter to the command line: `--mapping_statistics`.

This will create the following:

* Count the total number of reads before and after trimming
* Scatterplots comparing all replicates (separate for both host and pathogen genes)
* Plots of the % of mapped/quantified reads
* Plots of RNA-class statistics

To see examples of this output, [click here](output.md#mapping-statistics).

## 8. Example usage

As discussed above in the [Read mapping and quantification section](#62-salmon---quantification-in-alignment-based-mode) above, there are different ways to run the pipeline:

These examples assume the checked-out pipeline path is `dualrnaseq/` and that `custom_genomes.config` defines the named host/pathogen references and any scheduler configuration. Docker examples require the local build described above; Singularity examples require a locally available `dualrnaseq.sif` built from the same environment.

### Example 1

* Using Docker

* Single end reads

* Host (Human) and pathogen (*E. coli*) genomes defined through `genomes.conf`

* Salmon - Selective alignment

```bash
nextflow run dualrnaseq/main.nf -profile docker -c custom_genomes.config \
--genome_host "GRCh38" --genome_pathogen "Escherichia_coli_K_12_DH10B" \
--input "folder_to_reads/*.fq.gz" --single_end --genomes_ignore \
--outdir "/outdir_folder/" \
--run_salmon_selective_alignment --libtype SF
```

### Example 2

* Using Docker

* Paired-end reads (unstranded)

* Host (Mouse) and pathogen (*C. trachomatis*) genomes defined through `genomes.conf`

* Salmon - quantification in alignment-based mode

* Custom kmer length

 ```bash
nextflow run dualrnaseq/main.nf -profile docker -c custom_genomes.config \
--genome_host "GRCm38" --genome_pathogen "C_trachomatis_strain_d" \
--input "folder_to_reads/*{1,2}.fastq.gz" --genomes_ignore \
--outdir "/outdir_folder/" \
--run_salmon_alignment_based_mode --libtype "IU" --incompatPrior 0.0 --kmer_length 19
```

### Example 3

* Using Singularity

* Single end reads

* Host (Human) and pathogen (*M. pneumoniae*) genomes defined through `genomes.conf`

* STAR - alignment-based genome mapping

* HTSeq - quantification of uniquely mapped reads

 ```bash
nextflow run dualrnaseq/main.nf -profile singularity -with-singularity dualrnaseq.sif -c custom_genomes.config \
--genome_host "GRCh38" --genome_pathogen "Mycoplasma_pneumoniae" \
--input "folder_to_reads/*.fq.gz" --single_end --genomes_ignore \
--outdir /outdir_folder/ \
--run_star --run_htseq_uniquely_mapped
```

### Example 4

* Run on a SGE cluster

* Using Singularity

* Single end reads

* Host (Human) and pathogen (*S. typhimurium*) genomes defined through `genomes.conf`

* All three modes with custom gene attributes

```bash
nextflow run dualrnaseq/main.nf -profile singularity -with-singularity dualrnaseq.sif -c custom_genomes.config \
--genome_host "GRCh38" --genome_pathogen "Salmonella_typhimurium" \
--input "folder_to_reads/*.fq.gz" --single_end --genomes_ignore \
--outdir "/outdir_folder/" \
--run_salmon_alignment_based_mode --libtype "SF" \
--run_salmon_selective_alignment \
--run_star --run_htseq_uniquely_mapped \
--gene_feature_gff_to_create_transcriptome_pathogen "[ID, sRNA, tRNA, rRNA]" \
--gene_feature_gff_to_quantify_pathogen "[ID, sRNA, tRNA, rRNA]"
```

## 9. Output files

Click [here](output.md) for a description on output files.

## 10. Job resources and submission

Nextflow handles job submissions on SLURM or other environments, and supervises running the jobs. Thus, Nextflow processes must run until the pipeline is finished. To achieve this, we recommend running in the background through `screen` / `tmux` or a similar tool. Alternatively, you can run dualrnaseq submitted by your job scheduler on a cluster.

It is also recommended to limit the Nextflow Java virtual machine memory. This can be achieved by adding the following line to your environment (typically in `~/.bashrc` or `~./bash_profile`):

```bash
NXF_OPTS='-Xms1g -Xmx4g'
```

### Automatic resubmission

Each step in the pipeline has a default set of requirements for the number of CPUs, memory and time. For most steps within the pipeline, if the job exits with an error code of `143` (exceeded requested resources), it will automatically resubmit with higher requirements (2 x original, then 3 x original). If these requests continue to fail, then the pipeline will stop.

### Custom resource requests

Wherever process-specific requirements are set in the pipeline, the default value can be changed by creating a custom config file. See the files hosted at [`nf-core/configs`](https://github.com/nf-core/configs/tree/master/conf) for examples.

If you are likely to be running `nf-core` pipelines regularly, it may be a good idea to request that your custom config file is uploaded to the `nf-core/configs` git repository. Before you do this please can you test that the config file works with your pipeline of choice using the `-c` parameter (see definition above). You can then create a pull request to the `nf-core/configs` repository with the addition of your config file, associated documentation file (see examples in [`nf-core/configs/docs`](https://github.com/nf-core/configs/tree/master/docs)), and amending [`nfcore_custom.config`](https://github.com/nf-core/configs/blob/master/nfcore_custom.config) to include your custom profile.

If you have any questions or issues please send us a message on [Slack](https://nf-co.re/join/slack).

### AWS Batch specific parameters

The AWS GitHub workflows are manual opt-in submissions. They require an already published analysis image accessible to Batch and an AWS job definition with a Nextflow 26.10.8 / Java >=17 launcher whose entrypoint is `nextflow run`. A locally built CI image cannot be used remotely. The full-data workflow additionally requires an accessible configuration URL; there is no bundled `test_full` profile. Submitting a Batch job does not verify successful completion.

Running the pipeline on AWS Batch requires a couple of specific parameters to be set according to your AWS Batch configuration. Please use [`-profile awsbatch`](https://github.com/nf-core/configs/blob/master/conf/awsbatch.config) and then specify all of the following parameters.

`--awsqueue`  The JobQueue that you intend to use on AWS Batch.

`--awsregion` The AWS region in which to run your job. Default is set to `eu-west-1` but can be adjusted to your needs.

`--awscli`  The [AWS CLI](https://www.nextflow.io/docs/latest/awscloud.html#aws-cli-installation) path in your custom AMI. Default: `/home/ec2-user/miniconda/bin/aws`.

Please make sure to also set the `-w/--work-dir` and `--outdir` parameters to a S3 storage bucket of your choice - you'll get an error message notifying you if you didn't.
