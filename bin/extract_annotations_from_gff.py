#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Apr  1 16:11:46 2020

@author: B. Mika-Gospodorz and R. Hayward

Input file: gff file
Output files: tsv file
Description: Used to extract annotations from gff file for each gene/transcript (transcript_id, transcript_name, gene_id, gene_name, gene_type) 
"""

import argparse
import pandas as pd
import os
from urllib.parse import unquote


def parse_attributes(text):
    attributes = {}
    for field in text.split(';'):
        field = field.strip()
        if not field:
            continue
        if '=' in field:
            key, value = field.split('=', 1)
        else:
            parts = field.split(None, 1)
            if len(parts) != 2:
                continue
            key, value = parts
        attributes[key.strip()] = unquote(value.strip().strip('"'))
    return attributes


# function to extract annotations from host gff file
def extract_gene_types_host(gff,gene_feature,gene_attribute):
    gene_type_host = []  # initialize list of dictionaries with genes/transcripts and their annotations
    for line in open(gff): #looping through GFF file
        d = line.rstrip()  #remove '\n'
        if d and not d.startswith('#'): # skip both commented and empty lines
            d = d.split('\t') # separating tabbed words into a list
            if len(d) != 9:
                continue
            if d[2] in gene_feature: # check if gene feature (3rd column of gff file) is present in list of features used in quantification
                      attributes = parse_attributes(d[8])
                      # extract ID of gene attribute
                      ID_pos_host = attributes.get(gene_attribute)
                      if not ID_pos_host:
                          continue
                      # extract gene type 
                      gt_host = attributes.get('gene_type', attributes.get('gene_biotype', attributes.get('biotype', d[2])))
                      if d[0] == 'chrM':    # if gene is located on Mitochondrial chromosome, set gene type as mitoRNA
                          g_type = 'mitoRNA'
                      elif gt_host.startswith('Pseudo_'): # if gene type contains Pseudo_ prefix, set gene type as pseudogene 
                          g_type = 'pseudogene'
                      elif 'tRNA' in gt_host:  # if gene type contains tRNA, set gene type as tRNA 
                          g_type = 'tRNA' 
                      else:
                          g_type = gt_host # set original gene type
                      # extract gene_id
                      ID_gene_pos_host = attributes.get('gene_id', attributes.get('Parent', ID_pos_host))
                      # extract gene_name
                      gene_name_host = attributes.get('gene_name', attributes.get('Name', ID_gene_pos_host))
                      # if quantification is performed at gene-level, store results for genes (in case of HTSeq, attribute is set to 'gene_id')
                      if gene_attribute.startswith('gene'): 
                          gene_type_host.append({'gene_id':ID_gene_pos_host,'gene_name':gene_name_host, 'gene_type':g_type})   
                      # store rusults for transcripts - in case of Salmon, attribute is set to 'parent'
                      else:  
                          # extract transcript_name
                          transcript_name_host = attributes.get('transcript_name', attributes.get('Name', ID_pos_host))
                          gene_type_host.append({'transcript_id' :ID_pos_host, 'transcript_name':transcript_name_host, 'gene_id':ID_gene_pos_host,'gene_name':gene_name_host, 'gene_type':g_type})                    
    return gene_type_host




# function to extract annotations from pathogen gff file
def extract_gene_types_pathogen(gff,gene_feature,gene_attribute):
    gene_type_pathogen = [] #create new list
    for line in open(gff): #looping through GFF file
        d = line.rstrip()  #remove '\n'
        if (not d.startswith('#') and (d != '')): #ignoring comments and blank lines
              d = d.split('\t') #separating tabbed words into a list
              if len(d) != 9:
                  continue
              if d[2] in gene_feature: #if values from 3rd col of GFF are in gene_feature
                attributes = parse_attributes(d[8])
                
                #Error handler to ignore rows that don't contain the same format as other rows
				#This is a common issue in bacterial GTFs/GFFs which are often composed with non-uniform rows
                ID_pos_pathogen = attributes.get(gene_attribute)
                if not ID_pos_pathogen:
                    continue
                    
                #Search for field 'Name/name' and store contents
                feature_name_pathogen = attributes.get('Name', attributes.get('name', ''))
                #Capture biotypes
                if d[2] == 'sRNA':
                    g_type = 'sRNA'
                elif d[2] == 'ncRNA':
                    g_type = 'ncRNA'
                elif d[2] == 'tRNA':
                    g_type = 'tRNA'
                elif d[2] == 'rRNA':
                    g_type = 'rRNA'
                else:
                    g_type = attributes.get('gene_biotype', attributes.get('gene_type', d[2]))
                gene_type_pathogen.append({gene_attribute: ID_pos_pathogen, 'name':feature_name_pathogen,'gene_type':g_type})   
    return gene_type_pathogen
    


parser = argparse.ArgumentParser(description="""extract annotations from gff""")
parser.add_argument("-gff", "--gff", metavar='<gff_annotations>', help="Path to gff file")
parser.add_argument("-f", "--gene_feature", nargs='+', help="gene features from 3rd column of gff file used for quantification")
parser.add_argument("-a", "--gene_attribute", help="gene attribute from 9th column of gff file")
parser.add_argument("-q_tool", "--quantifier", metavar='<quantifier>', help="name of quantifier")
parser.add_argument("-org", "--organism", help = 'host or pathogen')
parser.add_argument("-o", "--output", metavar='<output>', help="output file name")

args = parser.parse_args()

# create list of gene features used in quantification
gene_features = [feature.replace('[' , '').replace(']','').replace(',','')  for feature in args.gene_feature]

if args.organism == 'pathogen': 
      # create dictionary of annotations for each gff entry with desired gene feature
      gene_types = extract_gene_types_pathogen(args.gff,gene_features, args.gene_attribute)
      # create data frame of quantified genes/transcripts with annotations (e.g. gene type and gene name)
      gene_annotations_pathogen_df = pd.DataFrame.from_dict(gene_types)
      # check if data frame returns any values  
      if gene_annotations_pathogen_df.empty:
        print('No features matched the input criteria of: ', gene_features, ' and ', args.gene_attribute)
      else:
      # save results
        gene_annotations_pathogen_df.to_csv(args.output + '_' + args.gene_attribute + '_' + args.quantifier + ".tsv",index =False, sep = '\t')     
        
elif args.organism == 'host':
    # dictionary of annotations for gff entries with desired gene feature
    gene_types = extract_gene_types_host(args.gff,gene_features, args.gene_attribute)
    # remove duplicates that occur in case of exons. Exons of the same isoforms have the same 'transcript_id'.
    gene_types_unique = pd.DataFrame(gene_types).drop_duplicates().to_dict('records')
    # create data frame of quantified genes/transcripts with annotations and save it
    gene_annotations_host_df = pd.DataFrame.from_dict(gene_types_unique)
    gene_annotations_host_df.to_csv(args.output + '_annotations_' + args.quantifier + ".tsv",index=False, sep = '\t')
