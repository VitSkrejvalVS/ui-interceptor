"""Deterministic workflows and security regressions, using synthetic projects."""
import contextlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.request
import urllib.error
import faulthandler

# Localhost regressions must not consult operating-system or CI proxy services.
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
if os.environ.get("CI"):
    faulthandler.dump_traceback_later(60, exit=True)

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from copytool import scan, apply, extract, load, save, safe, bind_review
from direct import edit, undo
from screens import group

class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name).resolve()
        self.root=self.base/'project'; self.root.mkdir()
        self.review=self.base/'review'
        self.source=self.root/'en.lproj'/'Localizable.strings'
        self.source.parent.mkdir()
        self.source.write_text('"onboarding.title" = "Welcome %@";\n"settings.done" = "Done";\n',encoding='utf-8')
    def scan(self):
        with contextlib.redirect_stdout(io.StringIO()) as out: scan(self.root,self.review)
        return json.loads(out.getvalue())
    def rows(self): return load(self.review/'catalog.json',[])

class Workflow(Fixture):
    def test_extraction_and_screen_mapping(self):
        self.assertEqual(self.scan()['strings'],2)
        rows=self.rows(); self.assertEqual(rows[0]['locale'],'en')
        self.assertEqual(rows[0]['screen'],'Onboarding')
        save(self.review/'screen-map.json',{'keys':{'onboarding.title':'Start'},'files':{'en.lproj/Localizable.strings':'Other'}})
        self.scan(); self.assertEqual([r['screen'] for r in self.rows()],['Start','Other'])
    def test_malformed_xcstrings_reported(self):
        (self.root/'Bad.xcstrings').write_text('{"strings": {"bad": null}}')
        self.assertEqual(self.scan()['skipped_files'],1)
        self.assertEqual(len(self.rows()),2)
    def test_cache_and_stable_ids(self):
        self.scan(); before=self.rows()[0]['id']
        self.assertEqual(self.scan()['cached'],1)
        self.source.write_text(self.source.read_text().replace('Welcome','Hello'))
        self.assertEqual(self.scan()['cached'],0)
        self.assertEqual(self.rows()[0]['id'],before)
    def test_direct_and_undo(self):
        self.scan(); x=self.rows()[0]
        edit(self.root,self.review,x,'Hello %@')
        self.assertIn('Hello %@',self.source.read_text())
        undo(self.root,self.review,{x['id']:x},x['id'])
        self.assertIn('Welcome %@',self.source.read_text())
    def test_placeholder_and_markup_rejected(self):
        self.scan(); x=self.rows()[0]
        for val in ['Hello','Hello %@ %@','<script>alert(1)</script> %@','Hello %@\n']:
            with self.subTest(val=val), self.assertRaises(ValueError): edit(self.root,self.review,x,val)
    def test_external_conflict_and_safe_undo(self):
        self.scan(); x=self.rows()[0]; edit(self.root,self.review,x,'Hello %@')
        self.source.write_text(self.source.read_text().replace('Hello','External'))
        with self.assertRaises(ValueError): undo(self.root,self.review,{x['id']:x},x['id'])
        self.assertIn('External',self.source.read_text())
    def test_xcstrings_and_variants(self):
        obj={'sourceLanguage':'en','strings':{'dashboard.title':{'localizations':{'en':{'stringUnit':{'state':'translated','value':'Dashboard'}},'cs':{'variations':{'plural':{}}}}}}}
        p=self.root/'Localizable.xcstrings';p.write_text(json.dumps(obj))
        self.assertEqual(self.scan()['unresolved'],1)
        x=next(r for r in self.rows() if r['mode']=='xcstrings')
        edit(self.root,self.review,x,'Overview')
        self.assertEqual(json.loads(p.read_text())['strings']['dashboard.title']['localizations']['en']['stringUnit']['value'],'Overview')
        undo(self.root,self.review,{x['id']:x},x['id'])
    def test_swift_discovery_is_manual(self):
        rows,n=extract('Views/GroupView.swift','Text("Welcome")\nButton("Continue") {}')
        self.assertEqual(len(rows),2); self.assertTrue(all(r['mode']=='manual' for r in rows))
        self.assertEqual(group(rows,{})[0]['screen'],'Group View')
    def test_legacy_queue_dry_run_and_apply(self):
        self.scan(); x=self.rows()[0]
        save(self.review/'changes.json',[{'id':x['id'],'original':x['text'],'text':'Hi %@'}])
        with contextlib.redirect_stdout(io.StringIO()): apply(self.root,self.review,False)
        self.assertIn('Welcome',self.source.read_text())
        with contextlib.redirect_stdout(io.StringIO()): apply(self.root,self.review,True)
        self.assertIn('Hi %@',self.source.read_text());self.assertEqual(load(self.review/'changes.json',None),[])
    def test_queue_conflict(self):
        self.scan();x=self.rows()[0]
        save(self.review/'changes.json',[{'id':x['id'],'original':x['text'],'text':'Hi %@'}])
        self.source.write_text(self.source.read_text()+'// external\n')
        with contextlib.redirect_stdout(io.StringIO()): apply(self.root,self.review,True)
        self.assertEqual(len(load(self.review/'apply-report.json',{})['issues']),1)
    def test_traversal_and_internal_paths(self):
        for rel in ['../elsewhere.strings',str(self.source),'.git/config','unsupported.txt']:
            with self.subTest(rel=rel),self.assertRaises(ValueError): safe(self.root,rel)
    def test_symlink_sources_and_review(self):
        outside=self.base/'outside';outside.mkdir();(outside/'Leak.strings').write_text('"secret"="private";')
        try: (self.root/'linked').symlink_to(outside,target_is_directory=True)
        except OSError: self.skipTest('Symlinks unavailable for current user')
        with self.assertRaises(ValueError):safe(self.root,'linked/Leak.strings')
        self.assertEqual(self.scan()['strings'],2)
        (self.review/'history.json').symlink_to(outside/'Leak.strings')
        with self.assertRaises(ValueError):save(self.review/'history.json',[])
        with self.assertRaises(ValueError):load(self.review/'history.json',[])
    def test_review_root_binding(self):
        self.scan();other=self.base/'other';other.mkdir()
        with self.assertRaises(ValueError):bind_review(other,self.review)
    def test_forged_locator(self):
        self.scan();x=self.rows()[0];x['key']='settings.done'
        with self.assertRaises(ValueError):edit(self.root,self.review,x,'Forged %@')
    def test_duplicate_keys_excluded(self):
        self.source.write_text('"same"="One";\n"same"="Two";')
        self.assertEqual(self.scan()['duplicate_ids'],1);self.assertEqual(self.rows(),[])
    def test_hardlinked_source_rejected(self):
        target=self.root/'copy.strings';os.link(self.source,target)
        with self.assertRaises(ValueError):safe(self.root,'copy.strings')

class BrowserAPI(Fixture):
    def start(self,forbid_dns=False):
        self.scan()
        command=[sys.executable,str(Path(__file__).resolve().parents[1]/'editor.py'),str(self.review/'catalog.json'),'--root',str(self.root)]
        if forbid_dns:
            script="import socket,runpy,sys,os; socket.getfqdn=lambda *args: (_ for _ in ()).throw(RuntimeError('DNS forbidden')); sys.argv=sys.argv[1:]; sys.path.insert(0,os.path.dirname(sys.argv[0])); runpy.run_path(sys.argv[0],run_name='__main__')"
            command=[sys.executable,'-c',script,*command[1:]]
        p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
        self.addCleanup(lambda: (p.terminate(),p.wait(timeout=10),p.stdout.close()))
        self.url=re.search(r'http://[^\s]+',p.stdout.readline()).group()
        with HTTP.open(self.url,timeout=5) as response: page=response.read().decode()
        self.token=re.search("const token='([^']+)'",page).group(1)
    def request(self,path,payload,**headers):
        data=json.dumps(payload).encode()
        req=urllib.request.Request(self.url+path,data=data,headers={'Content-Type':'application/json','X-Review-Token':self.token,**headers})
        return HTTP.open(req,timeout=5)
    def test_server_never_uses_reverse_dns(self):
        self.start(forbid_dns=True)
        with HTTP.open(self.url+"/catalog",timeout=5) as response:
            self.assertEqual(len(json.load(response)["catalog"]),2)
    def test_single_bulk_and_undo(self):
        self.start(); rows=self.rows()
        def e(x,t):return {'id':x['id'],'original':x['text'],'text':t}
        with self.request('/changes',[e(rows[0],'Hello %@'),e(rows[1],'Finished')]) as r:
            result=json.load(r);self.assertEqual(len(result['success']),2);self.assertEqual(result['errors'],[])
        with self.request('/undo',{'id':rows[0]['id']}) as r:self.assertEqual(json.load(r)['catalog'][0]['text'],'Welcome %@')
    def test_cross_origin_host_token_and_shape(self):
        self.start()
        for headers,payload in [({'Origin':'https://evil.example'},[]),({'Host':'evil.example'},[]),({'X-Review-Token':'wrong'},[]),({},[None]),({},{}),({},[{'id':[]}])]:
            with self.subTest(headers=headers,payload=payload),self.assertRaises(urllib.error.HTTPError) as error:self.request('/changes',payload,**headers)
            self.assertIn(error.exception.code,[400,403]);error.exception.close()
        req=urllib.request.Request(self.url+'/catalog',headers={'Host':'evil.example'})
        with self.assertRaises(urllib.error.HTTPError) as error:HTTP.open(req,timeout=5)
        error.exception.close()
    def test_bulk_partial_failure_and_stale_edit(self):
        self.start();rows=self.rows()
        payload=[{'id':rows[0]['id'],'original':rows[0]['text'],'text':'Missing placeholder'},{'id':rows[1]['id'],'original':rows[1]['text'],'text':'Saved'}]
        with self.request('/changes',payload) as r:
            result=json.load(r);self.assertEqual(len(result['success']),1);self.assertEqual(len(result['errors']),1)
        with self.request('/changes',[payload[1]]) as r:self.assertEqual(len(json.load(r)['errors']),1)
        self.assertIn('Welcome %@',self.source.read_text())
    def test_no_static_file_serving(self):
        self.start()
        for path in ['/../en.lproj/Localizable.strings','/.git/config','/history.json']:
            with self.assertRaises(urllib.error.HTTPError) as error:HTTP.open(self.url+path,timeout=5)
            self.assertEqual(error.exception.code,404);error.exception.close()

if __name__=='__main__':unittest.main()
