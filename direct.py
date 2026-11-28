"""Direct localization edits with optimistic concurrency and reversible history."""
import json, os, tempfile, time, re
from pathlib import Path
from copytool import safe, read, extract, PLACE, load, save, bind_review

def atomic(p,s):
    fd,tmp=tempfile.mkstemp(dir=p.parent); os.close(fd)
    try:
        Path(tmp).write_bytes(s.encode()); os.chmod(tmp,p.stat().st_mode & 0o777); os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def replace(root,x,old,new):
    if not isinstance(new,str) or sorted(PLACE.findall(old))!=sorted(PLACE.findall(new)) or re.search(r'[<>\\]|[\x00-\x1f]',old+new):
        raise ValueError('Complex formatting or placeholders: manual review required')
    p=safe(root,x['file']); s=read(p)
    rows,_=extract(x['file'],s)
    matches=[r for r in rows if r['id']==x['id']]
    if len(matches)!=1 or any(matches[0].get(k)!=x.get(k) for k in ('mode','key','locale')) or matches[0]['text']!=old:
        raise ValueError('Source changed or invalid locator; rescan before editing')
    if x['mode']=='xcstrings':
        obj=json.loads(s); unit=obj['strings'][x['key']]['localizations'][x['locale']]['stringUnit']
        if unit['value']!=old: raise ValueError('Source changed; rescan before editing')
        unit['value']=new
        result=json.dumps(obj,ensure_ascii=False,indent=2)+'\n'
        # JSON serialization preserves all data, but may normalize formatting.
    elif x['mode']=='literal':
        r=matches[0]; result=s[:r['start']]+json.dumps(new,ensure_ascii=False)+s[r['end']:]
    else: raise ValueError('Unsupported direct edit')
    if read(p)!=s: raise ValueError('Concurrent source change')
    safe(root,x['file']); atomic(p,result)

def edit(root,review,x,new):
    root,review=bind_review(root,review)
    old=x['text']; history=load(review/'history.json',[])
    if old==new:return
    replace(root,x,old,new)
    history.append({'id':x['id'],'entry':dict(x),'old':old,'new':new,'time':time.time()})
    save(review/'history.json',history); x['text']=new

def undo(root,review,items,ident):
    root,review=bind_review(root,review)
    history=load(review/'history.json',[])
    idx=next((i for i in range(len(history)-1,-1,-1) if history[i]['id']==ident and not history[i].get('undone')),None)
    if idx is None:raise ValueError('No edit to undo')
    h=history[idx]; x=items[ident]
    if x['text']!=h['new']:raise ValueError('Current value does not match history')
    if any(h['entry'].get(k)!=x.get(k) for k in ('file','mode','key','locale','id')): raise ValueError('History locator mismatch')
    replace(root,x,h['new'],h['old']); x['text']=h['old']; h['undone']=True; save(review/'history.json',history)
