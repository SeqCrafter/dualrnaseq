#!/bin/bash

#-------------------------
#
# Description: 
# Script to count multi mapped reads (paired-end reads) from .bam file
#
# Created by B. Mika-Gospodorz
# Date: 17th July 2020
#
# Input files:  $1 bam file 
# 		$2 reference_host_names.txt file that contains host references extracted with extract_reference_names_from_fasta_files.sh
# 		$3 reference_pathogen_names.txt file that contains pathogen references extracted with extract_reference_names_from_fasta_files.sh
# 		$4 sample name
# 		$5 output file name *_multi_mapped.txt
# Output: *_multi_mapped.txt file with list of multi-mapped reads
#
#-------------------------


set -euo pipefail

bam_file=$1
host_reference_names=$2
pathogen_reference_names=$3
sample_name=$4
out_name=$5


# count reads that mapped onto multiple positions of host genome (-f 66 to extract read mapped in proper pair and first in pair) 
host=$(samtools view -f 66 "$bam_file" | awk -F '\t' 'FILENAME == ARGV[1] {refs[$1]=1; next} $3 in refs {nh=0; hi=0; for(i=12;i<=NF;i++) {if($i ~ /^NH:i:/) nh=substr($i,6)+0; if($i=="HI:i:1") hi=1} if(nh>1 && hi) n++} END {print n+0}' "$host_reference_names" -)
# count reads that mapped onto multiple positions of pathogen genome 
pathogen=$(samtools view -f 66 "$bam_file" | awk -F '\t' 'FILENAME == ARGV[1] {refs[$1]=1; next} $3 in refs {nh=0; hi=0; for(i=12;i<=NF;i++) {if($i ~ /^NH:i:/) nh=substr($i,6)+0; if($i=="HI:i:1") hi=1} if(nh>1 && hi) n++} END {print n+0}' "$pathogen_reference_names" -)
# combine information about host and pathogen multi-mapped reads
printf '%s host %s\n%s pathogen %s\n' "$sample_name" "$host" "$sample_name" "$pathogen" > "$out_name"

