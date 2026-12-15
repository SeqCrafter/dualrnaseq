#!/usr/bin/env Rscript

#-------------------------
#
# Description: 
# Combine Pathogen quantification summaries (including ambig and unique metrics) into one DF
#
# Created by R. Hayward
# Date: 1st September 2020
#
# Input args:   [1] = salmon/*/aux_info/*_pathogen_quant_ambig_uniq.sf
# Output file: "pathogen_quant_combined_ambig_uniq.tsv"
#
#-------------------------

args<-commandArgs(TRUE)

# Get file list
file_list <- sort(list.files(path="salmon", pattern = "_pathogen_quant_ambig_uniq\\.sf$", recursive = TRUE, full.names = TRUE))
if (!length(file_list)) stop("No pathogen ambiguity quantification files found")
sample_names <- sub("_pathogen_quant_ambig_uniq\\.sf$", "", basename(file_list))
if (anyDuplicated(sample_names)) stop("Duplicate pathogen sample names")
ldf <- lapply(seq_along(file_list), function(i) {
  table <- read.delim(file_list[i], stringsAsFactors = FALSE, check.names = FALSE,
                      colClasses = c("character", rep("numeric", 6)))
  if (anyDuplicated(table$Name)) stop("Duplicate transcript IDs in ", file_list[i])
  if (i > 1) table <- table[, setdiff(names(table), c("Length", "EffectiveLength")), drop = FALSE]
  metrics <- !names(table) %in% c("Name", "Length", "EffectiveLength")
  names(table)[metrics] <- paste0(sample_names[i], "_", names(table)[metrics])
  table
})
# Join by transcript ID, not by sample-dependent row position.
df.final_v2 <- Reduce(function(x, y) merge(x, y, by = "Name", all = TRUE, sort = TRUE), ldf)

#Save
write.table(df.final_v2, "pathogen_quant_combined_ambig_uniq.tsv", row.names = F, sep = "\t", quote = F)
