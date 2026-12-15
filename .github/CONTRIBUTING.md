# nf-core/dualrnaseq: Contributing Guidelines

Hi there!
Many thanks for taking an interest in improving nf-core/dualrnaseq.

We try to manage the required tasks for nf-core/dualrnaseq using GitHub issues, you probably came to this page when creating one.
Please use the pre-filled template to save time.

However, don't be put off by this template - other more general issues and suggestions are welcome!
Contributions to the code are even more welcome ;)

> If you need help using or modifying nf-core/dualrnaseq then the best place to ask is on the nf-core Slack [#dualrnaseq](https://nfcore.slack.com/channels/dualrnaseq) channel ([join our Slack here](https://nf-co.re/join/slack)).

## Contribution workflow

If you'd like to write some code for nf-core/dualrnaseq, the standard workflow is as follows:

1. Check that there isn't already an issue about your idea in the [nf-core/dualrnaseq issues](https://github.com/nf-core/dualrnaseq/issues) to avoid duplicating work
    * If there isn't one already, please create one so that others know you're working on this
2. [Fork](https://help.github.com/en/github/getting-started-with-github/fork-a-repo) the [nf-core/dualrnaseq repository](https://github.com/nf-core/dualrnaseq) to your GitHub account
3. Make the necessary changes / additions within your forked repository following [Pipeline conventions](#pipeline-contribution-conventions)
4. Use current [nf-core tools](https://github.com/nf-core/tools) and `nf-core pipelines schema build .` to add any new parameters to the pipeline JSON schema.
5. Submit a Pull Request against the `dev` branch and wait for the code to be reviewed and merged

If you're not used to this workflow with git, you can start with some [docs from GitHub](https://help.github.com/en/github/collaborating-with-issues-and-pull-requests) or even their [excellent `git` resources](https://try.github.io/).

## Tests

When you create a pull request with changes, [GitHub Actions](https://github.com/features/actions) will run automatic tests.
Typically, pull-requests are only fully reviewed when these tests are passing, though of course we can help out before then.

There are typically two types of tests that run:

### Lint tests

`nf-core` has a [set of guidelines](https://nf-co.re/developers/guidelines) which all pipelines must adhere to.
The [nf-core/tools repository](https://github.com/nf-core/tools) provides checks using `nf-core pipelines lint <pipeline-directory>`. The updated CI runs this command with current tooling. The DSL2 migration does not claim full current template/lint compliance, and no local tests or lint commands were run for this update.

If any failures or warnings are encountered, please follow the listed URL for more documentation.

### Pipeline tests

Each `nf-core` pipeline should be set up with a minimal set of test-data.
`GitHub Actions` then runs the pipeline on this data to ensure that it exits successfully.
If there are any failures then the automated tests fail.
CI is configured for Nextflow 25.10.0 and 26.10.8 using `NXF_SYNTAX_PARSER=v2`. It builds the checked-in Dockerfile as `nfcore/dualrnaseq:2.0.0` for every job and covers trimming, each quantification mode, combined modes, and optional QC/statistics. Configured coverage is not a claim that CI has passed.

## Patch

:warning: Only in the unlikely and regretful event of a release happening with a bug.

* On your own fork, make a new branch `patch` based on `upstream/master`.
* Fix the bug, and bump version (X.Y.Z+1).
* A PR should be made on `master` from patch to directly this particular bug.

## Getting help

For further information/help, please consult the [nf-core/dualrnaseq documentation](https://nf-co.re/dualrnaseq/usage) and don't hesitate to get in touch on the nf-core Slack [#dualrnaseq](https://nfcore.slack.com/channels/dualrnaseq) channel ([join our Slack here](https://nf-co.re/join/slack)).

## Pipeline contribution conventions

To make the nf-core/dualrnaseq code and processing logic more understandable for new contributors and to ensure quality, we semi-standardise the way the code and other contributions are written.

### Adding a new step

If you wish to contribute a new step, please use the following coding standards:

1. Define DSL2 process inputs without `from`; wire input channels through the workflow's explicit process call.
2. Write the process block (see below).
3. Define process outputs with named `emit` ports where useful; consume them through the process call output rather than DSL1 `into` forks.
4. Add any new flags/options to `nextflow.config` with a default (see below).
5. Add any new flags/options to `nextflow_schema.json` with help text (with `nf-core pipelines schema build .`)
6. Add any new flags/options to the help message (for integer/text parameters, print to help the corresponding `nextflow.config` parameter).
7. Add sanity checks for all relevant parameters.
8. Add any new software to the `scrape_software_versions.py` script in `bin/` and the version command to the `scrape_software_versions` process in `main.nf`.
9. Validate runtime behavior when testing is authorized; this migration was explicitly limited to static review and CI configuration.
10. Add relevant analysis coverage in `.github/workflows/ci.yml`.
11. If applicable add a [MultiQC](https://https://multiqc.info/) module.
12. Update MultiQC config `assets/multiqc_config.yaml` so relevant suffixes, name clean up, General Statistics Table column order, and module figures are in the right order.
13. Optional: Add any descriptions of MultiQC report sections and output files to `docs/output.md`.

### Default values

Parameters should be initialised / defined with default values in `nextflow.config` under the `params` scope.

Once there, use `nf-core pipelines schema build .` to add to `nextflow_schema.json`. Keep defaults consistent with their JSON Schema types; feature lists are arrays. The schema retains draft-07, accepted by current nf-core tooling.

### Default processes resource requirements

Sensible defaults for process resource requirements (CPUs / memory / time) for a process should be defined in `conf/base.config`. These should generally be specified generic with `withLabel:` selectors so they can be shared across multiple processes/steps of the pipeline. A nf-core standard set of labels that should be followed where possible can be seen in the [nf-core pipeline template](https://github.com/nf-core/tools/blob/master/nf_core/pipeline-template/%7B%7Bcookiecutter.name_noslash%7D%7D/conf/base.config), which has the default process as a single core-process, and then different levels of multi-core configurations for increasingly large memory requirements defined with standardised labels.

The process resources can be passed on to the tool dynamically within the process with the `${task.cpus}` and `${task.memory}` variables in the `script:` block.

### Naming schemes

Please use the following naming schemes, to make it easy to understand what is going where.

* initial process channel: `ch_output_from_<process>`
* intermediate and terminal channels: `ch_<previousprocess>_for_<nextprocess>`

### Nextflow version bumping

If you use a new Nextflow feature, update `manifest.nextflowVersion` in `nextflow.config` and the minimum-version CI matrix together. Also update the latest pinned stable version after checking the upstream release.

### Software version reporting

If you add a new tool to the pipeline, please ensure you add the information of the tool to the `get_software_version` process.

Add to the script block of the process, something like the following:

```bash
<YOUR_TOOL> --version &> v_<YOUR_TOOL>.txt 2>&1 || true
```

or

```bash
<YOUR_TOOL> --help | head -n 1 &> v_<YOUR_TOOL>.txt 2>&1 || true
```

You then need to edit the script `bin/scrape_software_versions.py` to:

1. Add a Python regex for your tool's `--version` output (as in stored in the `v_<YOUR_TOOL>.txt` file), to ensure the version is reported as a `v` and the version number e.g. `v2.1.1`
2. Add a HTML entry to the `OrderedDict` for formatting in MultiQC.

### Images and figures

For overview images and other documents we follow the nf-core [style guidelines and examples](https://nf-co.re/developers/design_guidelines).
