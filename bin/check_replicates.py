#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jul 21 14:55:44 2020
Modified 3rd Dec 2020

@author: B.Mika-Gospodorz and R. Hayward


Input file: list of sample names from input files
Output: 'true' or 'false'
Description: Used to identify if there are replicates in the input files
"""

import argparse
from collections import Counter
parser = argparse.ArgumentParser(description="""Are there replicates?""")
parser.add_argument("-s", "--sample_names", metavar='<sample_names>', nargs='+')
args = parser.parse_args()

sample_names = [feature.replace('[' , '').replace(']','').replace(',','') for feature in args.sample_names] #format input file names
# Match scatter_plots.py, which groups samples by their final-underscore prefix.
groups = Counter(name.rsplit('_', 1)[0] for name in set(sample_names) if '_' in name)
print('true' if any(count >= 2 for count in groups.values()) else 'false')
