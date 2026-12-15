#!/usr/bin/env python3
from __future__ import print_function
from collections import OrderedDict
import re
import csv
from html import escape

regexes = {
    "nf-core/dualrnaseq": ["v_pipeline.txt", r"(\S+)"],
    "Nextflow": ["v_nextflow.txt", r"(\S+)"],
    "FastQC": ["v_fastqc.txt", r"FastQC v(\S+)"],
    "MultiQC": ["v_multiqc.txt", r"multiqc, version (\S+)"],
    "Python": ["v_python.txt", r"Python (\S+)"],
    "R": ["v_r.txt", r"R version (\S+)"],
    "Cutadapt": ["v_cutadapt.txt", r"^(\d[^\s]*)"],
    "STAR": ["v_star.txt", r"^(\d[^\s]*)"],
    "HTSeq": ["v_htseq.txt", r"(?:HTSeq\s+)?(\d+\.\d+[^\s]*)"],
    "Samtools": ["v_samtools.txt", r"samtools (\S+)"],
    "gffread": ["v_gffread.txt", r"(?:gffread\s+v?)?(\d+\.\d+[^\s]*)"],
    "Salmon": ["v_salmon.txt", r"salmon (\S+)"],
    "procps-ng": ["v_procps.txt", r"procps-ng (\S+)"],
}
results = OrderedDict()

# Search each file using its regex
for k, v in regexes.items():
    results[k] = "N/A"
    try:
        with open(v[0]) as x:
            versions = x.read()
            match = re.search(v[1], versions, re.IGNORECASE | re.MULTILINE)
            if match:
                results[k] = "v{}".format(match.group(1))
    except FileNotFoundError:
        pass

# Dump to YAML
print(
    """
id: 'software_versions'
section_name: 'nf-core/dualrnaseq Software Versions'
section_href: 'https://github.com/nf-core/dualrnaseq'
plot_type: 'html'
description: 'are collected at run time from the software output.'
data: |
    <dl class="dl-horizontal">
"""
)
for k, v in results.items():
    print("        <dt>{}</dt><dd><samp>{}</samp></dd>".format(escape(k), escape(v)))
print("    </dl>")

# Write out regexes as csv file:
with open("software_versions.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["software", "version"])
    writer.writerows(results.items())
