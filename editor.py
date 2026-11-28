#!/usr/bin/env python3
"""UI Interceptor v3.1.0 local UI copy review server. Python standard library only."""
import json, sys, secrets, os
import argparse
from direct import edit, undo
from copytool import load, save, bind_review, check_private
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from socketserver import TCPServer
parser=argparse.ArgumentParser(); parser.add_argument('catalog'); parser.add_argument('--root',required=True); args=parser.parse_args()
root=Path(args.root).resolve()
catalog_path = check_private(Path(args.catalog))
review=catalog_path.parent
root,review=bind_review(root,review)
queue_path = catalog_path.with_name('changes.json')
catalog = load(catalog_path,[])
items = {x['id']: x for x in catalog}
assert len(items) == len(catalog), 'Duplicate IDs'
lock = Lock()
token = secrets.token_urlsafe(24)
PAGE = r'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UI Interceptor</title><style>
*{box-sizing:border-box}body{font:15px system-ui;margin:0;background:#f4f5f7;color:#20242a}main{max-width:1000px;margin:auto;padding:28px 18px}header{position:sticky;top:0;background:#f4f5f7;padding:12px 0;z-index:1}h1{margin:0 0 8px}input,textarea,button,select{font:inherit}input,select,textarea{border:1px solid #c9cdd3;border-radius:7px;padding:10px;background:white;color:inherit}input{flex:1;min-width:120px}textarea{width:100%;min-height:64px;resize:vertical}button{border:0;border-radius:7px;padding:9px 13px;background:#243b58;color:white;cursor:pointer}button:disabled{opacity:.5;cursor:default}.secondary{background:#e5e8ec;color:#222}.bar,.actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.entry{background:white;border:1px solid #ddd;border-radius:12px;padding:16px;margin:12px 0}.meta{font-size:12px;color:#666;overflow-wrap:anywhere}.edit{display:flex;gap:10px;align-items:flex-start;margin-top:8px}.edit textarea{flex:1;min-width:0}.original{white-space:pre-wrap;overflow-wrap:anywhere;color:#666;font-size:13px;margin:8px 0}.dirty{border-color:#b77718}.status{font-size:13px;color:#526174}button[hidden]{display:none}

body{height:100dvh;overflow:hidden}main{max-width:none;height:100%;display:flex;flex-direction:column;padding:16px 22px}header{flex:none;position:static}.workspace{display:grid;grid-template-columns:240px minmax(0,1fr);gap:22px;min-height:0;flex:1}.navigator{overflow:auto;background:white;border:1px solid #ddd;border-radius:12px;padding:12px}.navigator h2{font-size:15px;margin:0 0 12px}.navigator a{display:flex;justify-content:space-between;gap:8px;padding:9px;color:#243b58;text-decoration:none;border-radius:6px;overflow-wrap:anywhere}.navigator a:hover,.navigator a:focus-visible{background:#e5e8ec}.navigator a[aria-current=true]{background:#243b58;color:white}.navigator small{white-space:nowrap}#entries{overflow:auto;min-width:0;padding:0 8px 24px;scroll-behavior:smooth}.chapter{scroll-margin-top:12px}.chapter h2{font-size:20px;margin:16px 0 8px}.chapter:first-child h2{margin-top:0}@media(max-width:650px){main{padding:10px}.workspace{grid-template-columns:1fr;grid-template-rows:minmax(75px,24%) minmax(0,1fr);gap:8px}.navigator{padding:8px}.navigator a{padding:5px}.navigator h2{margin:0 0 4px}header p{margin:5px 0}}@media(prefers-reduced-motion:reduce){#entries{scroll-behavior:auto}}
</style><main><header><h1>UI Interceptor</h1><p>Intercept your UI copy. Edit it. Ship it.</p><div class="bar"><input id="search" placeholder="Search text, screen or file"><select id="locale"><option value="">All languages</option></select><select id="filter"><option value="all">All entries</option><option value="dirty">Unsubmitted edits</option><option value="approved">Approved changes</option></select><button id="bulk">Submit all edits</button></div><p id="status" role="status" class="status"></p></header><div class="workspace"><nav class="navigator" aria-label="Application screens"><h2>Screens</h2><div id="screen-list"></div></nav><section id="entries" aria-label="Screen texts"></section></div></main><script>
const token='__TOKEN__';let data=[], approved={},drafts={},undoable=[];const $=id=>document.getElementById(id);const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);const saved=x=>own(approved,x.id)?approved[x.id].text:x.text;const value=x=>own(drafts,x.id)?drafts[x.id]:saved(x);const dirty=x=>value(x)!==saved(x);let busy=false;
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n}
function stats(){ $('status').textContent=`${data.length} strings · ${data.filter(dirty).length} unsubmitted edits · ${Object.keys(approved).length} approved changes`; $('bulk').disabled=busy||!data.some(dirty) }
async function submit(xs){if(busy)return;busy=true;stats();try{const r=await fetch('/changes',{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':token},body:JSON.stringify(xs.map(x=>({id:x.id,original:x.text,text:value(x)})))});if(!r.ok)throw Error(await r.text());const j=await r.json();data=j.catalog;approved=Object.fromEntries(j.changes.map(x=>[x.id,x]));undoable=j.undoable;j.success.forEach(id=>delete drafts[id]);if(j.errors.length)alert(j.errors.join('\n'));render()}catch(e){alert('Could not save: '+e.message)}finally{busy=false;render()}}
function navigation(groups){const nav=$('screen-list');nav.replaceChildren();for(const [name,section] of groups){const a=el('a',name);a.href='#'+section.id;a.append(el('small',String(section.querySelectorAll('.entry').length)));a.onclick=e=>{e.preventDefault();section.scrollIntoView({block:'start'});for(const l of nav.querySelectorAll('a'))l.removeAttribute('aria-current');a.setAttribute('aria-current','true');history.replaceState(null,'',a.href)};nav.append(a)}if(!groups.size)nav.append(el('div','No matching screens','meta'))}
function render(){const root=$('entries');const previous=root.scrollTop;root.replaceChildren();const groups=new Map();let q=$('search').value.toLowerCase(),f=$('filter').value;for(const x of [...data].sort((a,b)=>(a.screen==='Unassigned')-(b.screen==='Unassigned')||a.screen.localeCompare(b.screen))){if(($('locale').value&&x.locale!==$('locale').value)||![x.text,value(x),x.screen,x.file,x.locale,x.kind].join(' ').toLowerCase().includes(q)||f==='dirty'&&!dirty(x)||f==='approved'&&!own(approved,x.id))continue;const card=el('article',undefined,'entry');const title=el('strong',`${x.screen||'General'} · ${x.kind||'Text'}`);card.append(title,el('div',`${x.locale||''} · ${x.file||''} · ${x.locator||''}`,'meta'));if(x.context)card.append(el('div',x.context,'meta'));card.append(el('div','Original: '+x.text,'original'));const row=el('div',undefined,'edit'),ta=el('textarea'),save=el('button','Submit'),reset=el('button','Reset','secondary'),mark=el('div',undefined,'status');ta.value=value(x);ta.setAttribute('aria-label',`${x.screen} ${x.kind}`);function update(){save.hidden=reset.hidden=!dirty(x);save.disabled=busy;ta.disabled=busy;card.classList.toggle('dirty',dirty(x));mark.textContent=own(approved,x.id)?'Queued for agent review':x.mode==='manual'?'Requires agent review':'Direct localization edit';stats()}ta.oninput=()=>{drafts[x.id]=ta.value;update()};save.onclick=()=>submit([x]);reset.onclick=()=>{delete drafts[x.id];render()};row.append(ta,save,reset);card.append(row,mark);if(undoable.includes(x.id)){const u=el('button','Undo last applied edit','secondary');u.onclick=async()=>{if(busy)return;busy=true;try{const r=await fetch('/undo',{method:'POST',headers:{'Content-Type':'application/json','X-Review-Token':token},body:JSON.stringify({id:x.id})});if(!r.ok)throw Error(await r.text());const j=await r.json();data=j.catalog;undoable=j.undoable;delete drafts[x.id]}catch(e){alert(e.message)}finally{busy=false;render()}};card.append(u)}const name=x.screen||'Unassigned';if(!groups.has(name)){const section=el('section',undefined,'chapter');section.id='screen-'+encodeURIComponent(name);section.append(el('h2',name));groups.set(name,section);root.append(section)}groups.get(name).append(card);update()}navigation(groups);root.scrollTop=previous;stats()}
$('locale').onchange=render;$('search').oninput=render;$('filter').onchange=render;$('bulk').onclick=()=>submit(data.filter(dirty));fetch('/catalog').then(r=>r.json()).then(j=>{data=j.catalog;undoable=j.undoable;for(const lang of [...new Set(data.map(x=>x.locale))].sort()){const o=el('option',lang);o.value=lang;$('locale').append(o)}approved=Object.fromEntries(j.changes.map(x=>[x.id,x]));render()}).catch(e=>$('status').textContent='Unable to load catalogue: '+e.message);
</script></html>'''
def read_queue():
    return load(queue_path,[])
def state():
    return {'catalog':catalog,'changes':read_queue(),'undoable':list({h['id'] for h in load(review/'history.json',[]) if not h.get('undone')})}
class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, kind='application/json'):
        if not isinstance(body, str): body=json.dumps(body, ensure_ascii=False)
        self.send_response(status); self.send_header('Content-Type',kind+'; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"); self.send_header('Referrer-Policy','no-referrer'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body.encode())
    def setup(self):
        super().setup(); self.connection.settimeout(10)
    def allowed(self):
        authority=f'127.0.0.1:{self.server.server_port}'
        if self.headers.get('Host')!=authority: return False
        if self.headers.get('Sec-Fetch-Site') in ('cross-site','same-site'): return False
        origin=self.headers.get('Origin')
        return origin is None or origin==f'http://{authority}'
    def do_GET(self):
        if not self.allowed(): return self.respond(403,'Forbidden','text/plain')
        if self.path=='/': self.respond(200,PAGE.replace('__TOKEN__',token),'text/html')
        elif self.path=='/catalog':
            with lock: self.respond(200,state())
        else: self.respond(404,'Not found','text/plain')
    def do_POST(self):
        if not self.allowed() or self.headers.get('Content-Type','').split(';')[0]!='application/json' or self.path not in ('/changes','/undo') or self.headers.get('X-Review-Token')!=token: return self.respond(403,'Forbidden','text/plain')
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=5_000_000: raise ValueError('Invalid payload size')
            edits=json.loads(self.rfile.read(size))
            if self.path=='/undo':
                if not isinstance(edits,dict) or not isinstance(edits.get('id'),str): raise ValueError('Invalid undo')
            elif not isinstance(edits,list) or len(edits)>10000 or any(not isinstance(e,dict) or not isinstance(e.get('id'),str) or not isinstance(e.get('text'),str) or not isinstance(e.get('original'),str) for e in edits):
                raise ValueError('Invalid edit list')
            with lock:
                if self.path=='/undo':
                    undo(root,review,items,edits['id']); save(catalog_path,catalog); return self.respond(200,state())
                current={x['id']:x for x in read_queue()}; success=[]; errors=[]
                for e in edits:
                    try:
                        x=items[e['id']]
                        if e['original']!=x['text'] or not isinstance(e['text'],str): raise ValueError('Stale or invalid edit')
                        if x['mode'] in ('literal','xcstrings'):
                            edit(root,review,x,e['text']); current.pop(x['id'],None)
                        elif e['text']==x['text']: current.pop(x['id'],None)
                        else: current[x['id']]={'id':x['id'],'original':x['text'],'text':e['text']}
                        success.append(x['id'])
                    except (ValueError,KeyError,TypeError,OSError) as exc: errors.append(str(e.get('id'))+': '+str(exc))
                save(catalog_path,catalog); save(queue_path,list(current.values()))
                self.respond(200,{**state(),'success':success,'errors':errors})
        except (ValueError, KeyError, TypeError, OSError) as e: self.respond(400,str(e),'text/plain')
class LocalServer(ThreadingHTTPServer):
    def server_bind(self):
        # The server is always loopback-only; avoid HTTPServer's reverse DNS lookup.
        TCPServer.server_bind(self)
        self.server_name='localhost'
        self.server_port=self.server_address[1]

server=LocalServer(('127.0.0.1',0),Handler)
server.timeout=10
print(f'UI Interceptor: http://127.0.0.1:{server.server_port}',flush=True)
try: server.serve_forever()
except KeyboardInterrupt: pass
finally: server.server_close()
