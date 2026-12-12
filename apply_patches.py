#!/usr/bin/env python3
"""Apply the pinned SMI patch series to a clean checkout. Python 3.5+."""
import csv
import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1] if len(sys.argv)>1 else os.getcwd()).expanduser().resolve()

def git(p, *args):
    return subprocess.check_output(['git','-C',str(p)]+list(args)).decode('utf-8','replace').strip()

if not (ROOT/'.repo').is_dir():
    sys.exit('ERROR: provide an Android repo checkout root.')
with (HERE/'BASE_REVISIONS.tsv').open(encoding='utf-8') as f:
    rows = list(csv.DictReader(f, delimiter='\t'))
with (HERE/'SHA256SUMS').open(encoding='utf-8') as f:
    for line in f:
        digest, name = line.rstrip('\n').split('  ',1)
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest() != digest:
            sys.exit('ERROR: checksum mismatch: '+name)
plan = []
# Preflight all pinned projects before touching any checkout.
for row in rows:
    p = ROOT/row['path']
    head = git(p,'rev-parse','HEAD')
    tree = git(p,'rev-parse','HEAD^{tree}')
    if git(p,'status','--porcelain','--untracked-files=no'):
        sys.exit('ERROR: tracked changes: '+str(p))
    if row['patches'] == '0':
        if head != row['base']:
            sys.exit('ERROR: wrong base: '+str(p))
        continue
    if tree == row['target_tree']:
        print('ALREADY APPLIED '+row['path'])
        continue
    if head != row['base']:
        sys.exit('ERROR: wrong base or partially applied series: '+str(p))
    if git(p,'status','--porcelain','--untracked-files=normal'):
        sys.exit('ERROR: untracked files in patch target: '+str(p))
    if not git(p,'config','--get','user.name') or not git(p,'config','--get','user.email'):
        sys.exit('ERROR: configure Git identity first.')
    patches = sorted((HERE/row['path']).glob('*.patch'))
    if len(patches) != int(row['patches']):
        sys.exit('ERROR: patch count mismatch: '+row['path'])
    plan.append((row,p,patches))
print('Preflight OK: {} projects to patch'.format(len(plan)), flush=True)
for row,p,patches in plan:
    print('APPLY '+row['path'], flush=True)
    result = subprocess.call(['git','-C',str(p),'-c','am.threeWay=false','am','--keep-cr','--whitespace=nowarn']+[str(x) for x in patches])
    if result:
        sys.exit('STOP: git am failed in {}. Inspect the conflict; git am --abort cancels only this series. Previously applied projects remain applied.'.format(p))
    if git(p,'rev-parse','HEAD^{tree}') != row['target_tree']:
        sys.exit('STOP: target tree mismatch: '+str(p))
    print('TREE MATCH '+row['path'], flush=True)
# Repo copyfiles are normally written at sync time, before patch application.
# The exporter checks they were unchanged between base and target.
print('SMI PATCHES: PASS (Git trees; no build performed)')
