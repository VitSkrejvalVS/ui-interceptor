"""Deterministic screen grouping; optional project-specific overrides."""
import re
from pathlib import Path

def label(s):
 s=re.sub(r'(?:Screen|Page|Controller)$','',s,flags=re.I)
 s=re.sub(r'([a-z0-9])([A-Z])',r'\1 \2',s)
 return re.sub(r'[_-]+',' ',s).strip().title()

def group(rows, overrides):
 for x in rows:
  key=x.get('key',''); path=Path(x['file']); explicit=overrides.get('keys',{}).get(key) if key else None
  explicit=explicit or overrides.get('files',{}).get(x['file'])
  if explicit: screen=explicit
  elif x['mode']=='manual':
   screen=label(path.stem) or 'Unassigned'
   for part in path.parts[:-1]:
    if part.lower() in {'onboarding','settings','dashboard','trends'}: screen=label(part); break
  elif re.match(r'^[A-Za-z][A-Za-z0-9_-]*[./][A-Za-z0-9_-]+',key) and not re.search(r'\s',key):
   screen=label(re.split(r'[./]',key)[0]) or 'Unassigned'
  elif path.stem.lower() not in {'localizable','strings','main','infoplist'}: screen=label(path.stem) or 'Unassigned'
  else: screen='Unassigned'
  x['screen']=screen
 return rows
