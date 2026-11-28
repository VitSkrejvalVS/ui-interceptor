#!/usr/bin/env python3
"""Conservative deterministic UI copy extraction and application."""
from screens import group
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path
SKIP={'.git','.build','build','dist','node_modules','Pods','vendor','DerivedData','.agents','.ui-copy','.ui-interceptor','Tests','tests','__tests__'}
SWIFT=re.compile(r'\b(Text|Button|Label|Toggle|Section|navigationTitle|accessibilityLabel|accessibilityHint|alert|confirmationDialog|TextField|SecureField)\s*\(\s*("(?:[^"\\\n]|\\.)*")')
STRINGS=re.compile(r'^\s*("(?:[^"\\\n]|\\.)*")\s*=\s*("(?:[^"\\\n]|\\.)*")\s*;',re.M)
PLACE=re.compile(r'%(?:\d+\$)?(?:[-+0 #]*\d*(?:\.\d+)?(?:ll|l|z)?[a-zA-Z@%])|\{[^{}]+\}')
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def check_private(p):
 p=Path(p).absolute()
 for part in [p, *p.parents]:
  if part.is_symlink(): raise ValueError('Symlink in review data path')
 return p

def load(p,default):
 p=check_private(p)
 return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default

def save(p,x):
 p=check_private(p); p.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 fd,tmp=tempfile.mkstemp(dir=p.parent)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:
   json.dump(x,f,ensure_ascii=False,indent=2); f.write('\n'); f.flush(); os.fsync(f.fileno())
  check_private(p); os.replace(tmp,p)
 finally:
  if os.path.exists(tmp): os.unlink(tmp)

def bind_review(root,review):
 root=Path(root).resolve(); review=check_private(review)
 if not root.is_dir(): raise ValueError('Project root must be a directory')
 if review==root or root.is_relative_to(review): raise ValueError('Review directory cannot contain project root')
 binding=load(review/'project.json',{})
 if binding and binding.get('root')!=str(root): raise ValueError('Review belongs to another project')
 save(review/'project.json',{'root':str(root),'version':'3.1.0'})
 return root,review

def read(p): return p.read_bytes().decode('utf-8')
def safe(root,rel):
 root=Path(root).resolve()
 if not isinstance(rel,str) or Path(rel).is_absolute() or '..' in Path(rel).parts: raise ValueError('Invalid source path')
 p=root/rel
 for part in [p,*p.parents]:
  if part==root: break
  if part.is_symlink(): raise ValueError('Symlink source access forbidden')
 p.resolve().relative_to(root)
 if any(x in SKIP or x.startswith('.') for x in Path(rel).parts) or p.suffix not in {'.swift','.strings','.xcstrings'}:
  raise ValueError('Unsupported source path')
 if p.exists() and (not p.is_file() or p.stat().st_nlink!=1): raise ValueError('Source must be a regular unlinked file')
 return p
def files(root,review):
 try:
  names=subprocess.check_output(['git','-C',str(root),'ls-files','-z','--cached','--others','--exclude-standard'],stderr=subprocess.DEVNULL).decode().split('\0')
  paths=(root/n for n in sorted(set(names)) if n)
 except (subprocess.CalledProcessError,FileNotFoundError):
  paths=(Path(d)/n for d,dirs,ns in os.walk(root) for _ in [dirs.__setitem__(slice(None),[x for x in dirs if x not in SKIP and not x.startswith('.')])] for n in ns)
 for p in paths:
  try: p=safe(root,p.relative_to(root).as_posix())
  except (ValueError,OSError): continue
  if p.is_symlink() or not p.is_file() or any(x in SKIP for x in p.relative_to(root).parts) or p.resolve().is_relative_to(review): continue
  if p.suffix in {'.swift','.strings','.xcstrings'}: yield p

def extract(rel,s):
 out=[]; unresolved=0
 def add(text,kind,loc,**extra):
  out.append(dict(id=digest(rel+'\0'+loc)[:24],text=text,screen=Path(rel).stem,kind=kind,locale=extra.pop('locale','source'),file=rel,locator=loc,**extra))
 if rel.endswith('.xcstrings'):
  obj=json.loads(s)
  if not isinstance(obj,dict) or not isinstance(obj.get('strings',{}),dict): raise ValueError('Invalid string catalogue structure')
  for key,entry in obj.get('strings',{}).items():
   if not isinstance(entry,dict) or not isinstance(entry.get('localizations',{}),dict): raise ValueError('Invalid localization entry')
   for lang,loc in entry.get('localizations',{}).items():
    if not isinstance(loc,dict) or not isinstance(loc.get('stringUnit',{}),dict): raise ValueError('Invalid localization unit')
    unit=loc.get('stringUnit',{}); val=unit.get('value')
    if isinstance(val,str): add(val,'Localization',json.dumps([key,lang],ensure_ascii=False),locale=lang,mode='xcstrings',key=key)
    if loc.get('variations') or loc.get('substitutions'): unresolved+=1
   if not entry.get('localizations'): unresolved+=1
 else:
  # Swift regex is discovery only: matches in comments and localization keys need human/agent review.
  pat=SWIFT if rel.endswith('.swift') else STRINGS
  for m in pat.finditer(s):
   raw=m.group(2)
   try: val=json.loads(raw)
   except ValueError: unresolved+=1; continue
   if not val.strip(): continue
   if pat is SWIFT:
    add(val,m.group(1),f'line {s.count(chr(10),0,m.start())+1}, offset {m.start(2)}',mode='manual'); continue
   try: key=json.loads(m.group(1))
   except ValueError: unresolved+=1; continue
   locale=next((x[:-6] for x in Path(rel).parts if x.endswith('.lproj')),'source')
   add(val,'Localization',key,locale=locale,mode='literal',key=key,start=m.start(2),end=m.end(2),raw=raw)
 return out,unresolved

def scan(root,review):
 root,review=bind_review(root,review)
 if load(review/'changes.json',[]): raise SystemExit('Pending approvals: use a new review directory or apply first.')
 cache=load(review/'cache.json',{}); new={}; catalog=[]; missed=[]; reused=0
 for p in files(root,review):
  rel=p.relative_to(root).as_posix()
  try:
   s=read(p); h=digest(s); old=cache.get(rel,{})
   if old.get('hash')==h and old.get('version')==2: rec=old; reused+=1
   else:
    rows,n=extract(rel,s); rec={'hash':h,'version':2,'rows':rows,'unresolved':n}
   new[rel]=rec; catalog.extend(rec['rows'])
  except (ValueError,OSError) as e: missed.append(rel)
 ids={}; duplicates=set()
 for x in catalog:
  if x['id'] in ids: duplicates.add(x['id'])
  ids[x['id']]=x
 catalog=[x for x in catalog if x['id'] not in duplicates]
 group(catalog,load(review/'screen-map.json',{})); save(review/'cache.json',new); save(review/'catalog.json',catalog); save(review/'scan-report.json',{'skipped_files':missed,'duplicate_ids':sorted(duplicates)})
 print(json.dumps({'files':len(new),'cached':reused,'strings':len(catalog),'manual':sum(x['mode']=='manual' for x in catalog),'unresolved':sum(x['unresolved'] for x in new.values()),'skipped_files':len(missed),'duplicate_ids':len(duplicates)}))

def apply(root,review,write):
 root,review=bind_review(root,review)
 catalog={x['id']:x for x in load(review/'catalog.json',[])}; cache=load(review/'cache.json',{}); changes=load(review/'changes.json',[]); groups={}; issues=[]; applied=[]
 for e in changes:
  x=catalog.get(e.get('id')); val=e.get('text')
  if not x or e.get('original')!=x['text'] or not isinstance(val,str): issues.append({'id':e.get('id'),'reason':'invalid approval'}); continue
  if x.get('mode') not in ('literal','xcstrings') or sorted(PLACE.findall(x['text']))!=sorted(PLACE.findall(val)) or re.search(r'[<>\\]|[\x00-\x1f]',x['text']+val): issues.append({'id':x['id'],'reason':'manual review required'}); continue
  groups.setdefault(x['file'],[]).append((x,val))
 for rel,es in groups.items():
  try:
   p=safe(root,rel); s=read(p)
   if digest(s)!=cache.get(rel,{}).get('hash'): raise ValueError('source changed since scan')
   fresh,_=extract(rel,s)
   for x,val in es:
    matches=[r for r in fresh if r['id']==x['id']]
    if len(matches)!=1 or any(matches[0].get(k)!=x.get(k) for k in ('text','mode','key','locale','start','end','raw')): raise ValueError('Invalid source locator; rescan')
   if len({x['id'] for x,val in es})!=len(es): raise ValueError('Duplicate approvals')
   if es[0][0]['mode']=='xcstrings':
    obj=json.loads(s)
    # Preserve file formatting by replacing only unique JSON value tokens; otherwise defer.
    for x,val in es:
     unit=obj['strings'][x['key']]['localizations'][x['locale']]['stringUnit']
     if unit['value']!=x['text']: raise ValueError('value mismatch')
     old=json.dumps(x['text'],ensure_ascii=False); matches=list(re.finditer(r'("value"\s*:\s*)'+re.escape(old)+r'(?=\s*[,}])',s))
     if len(matches)!=1: raise ValueError('ambiguous JSON value token')
     m=matches[0]; a=m.start()+len(m.group(1)); s=s[:a]+json.dumps(val,ensure_ascii=False)+s[m.end():]; unit['value']=val
    if json.loads(s)!=obj: raise ValueError('JSON validation failed')
   else:
    for x,val in sorted(es,key=lambda t:t[0]['start'],reverse=True):
     a,b=x['start'],x['end']
     if s[a:b]!=x['raw']: raise ValueError('literal mismatch')
     s=s[:a]+json.dumps(val,ensure_ascii=False)+s[b:]
   if write:
    if digest(read(p))!=cache[rel]['hash']: raise ValueError('source changed during apply')
    safe(root,rel)
    fd,tmp=tempfile.mkstemp(dir=p.parent); os.close(fd)
    try:
     Path(tmp).write_bytes(s.encode()); os.chmod(tmp,p.stat().st_mode & 0o777); os.replace(tmp,p)
    finally:
     if os.path.exists(tmp): os.unlink(tmp)
   applied.extend(x['id'] for x,v in es)
  except (OSError,ValueError,KeyError) as e: issues.extend({'id':x['id'],'reason':str(e)} for x,v in es)
 save(review/'apply-report.json',{'written':write,'safe_ids':applied,'issues':issues})
 if write:
  save(review/'changes.json',[e for e in changes if e.get('id') not in applied]); save(review/'applied.json',load(review/'applied.json',[])+[e for e in changes if e.get('id') in applied])
 print(json.dumps({'written':write,'safe':len(applied),'needs_review':len(issues),'report':'apply-report.json'}))

def main():
 p=argparse.ArgumentParser(); p.add_argument('command',choices=['scan','apply']); p.add_argument('--root',required=True); p.add_argument('--review',required=True); p.add_argument('--write',action='store_true'); a=p.parse_args(); root=Path(a.root).resolve(); review=check_private(Path(a.review))
 if a.command=='scan': scan(root,review)
 else: apply(root,review,a.write)
if __name__=='__main__': main()
