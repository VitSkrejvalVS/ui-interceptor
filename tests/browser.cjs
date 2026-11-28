/* Real-browser regression suite. Requires dev-only Playwright and Chromium. */
const {chromium}=require('playwright');
const {spawn,spawnSync}=require('node:child_process');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const assert=require('node:assert/strict');
const readline=require('node:readline');
(async()=>{
  const base=fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(),'ui-interceptor-')));
  const repo=path.resolve(__dirname,'..'), root=path.join(base,'project'), review=path.join(base,'review');
  fs.cpSync(path.join(repo,'examples/demo'),root,{recursive:true});
  fs.mkdirSync(review);
  fs.writeFileSync(path.join(review,'screen-map.json'),JSON.stringify({keys:{'group.title':'Group View','group.description':'Group View','group.invite':'Group View'}}));
  // Injection payload is a value, never executable page content.
  fs.appendFileSync(path.join(root,'en.lproj/Localizable.strings'),'\n"notifications.untrusted" = "<img src=x onerror=window.INJECTED=1>";\n');
  const python=process.env.PYTHON || (process.platform==='win32'?'python':'python3');
  const scan=spawnSync(python,[path.join(repo,'copytool.py'),'scan','--root',root,'--review',review],{encoding:'utf8'});
  assert.equal(scan.status,0,scan.stderr);
  const server=spawn(python,[path.join(repo,'editor.py'),path.join(review,'catalog.json'),'--root',root],{stdio:['ignore','pipe','pipe']});
  let browser, stderr=''; server.stderr.on('data',d=>stderr+=d);
  try{
    const url=await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(Error('Server startup timeout: '+stderr)),15000);
      readline.createInterface({input:server.stdout}).on('line',line=>{const m=line.match(/http:\/\/\S+/);if(m){clearTimeout(timer);resolve(m[0]);}});
      server.on('exit',code=>{clearTimeout(timer);reject(Error('Server exited '+code+': '+stderr));});
    });
    browser=await chromium.launch({headless:true});
    const page=await browser.newPage({viewport:{width:1440,height:1000},reducedMotion:'reduce'});
    const errors=[];page.on('pageerror',e=>errors.push(e.message));
    const external=[];page.on('request',r=>{if(!r.url().startsWith(url))external.push(r.url());});
    await page.goto(url);await page.locator('.entry').last().waitFor();
    assert.equal(await page.title(),'UI Interceptor');
    assert.equal(await page.locator('.navigator a').count(),6);
    assert.equal(await page.locator('.entry').count(),38);
    assert.equal(await page.locator('img').count(),0);
    assert.equal(await page.evaluate(()=>window.INJECTED),undefined);
    assert.equal((await page.locator('#status').innerText()).split(' ')[0],'38');
    // Anchor navigation and in-memory drafts.
    const first=page.locator('textarea').first(); const original=await first.inputValue();
    await first.fill('A clearer dashboard');
    await page.getByRole('link',{name:/Settings/}).click({force:true});
    assert.match(await page.evaluate(()=>location.hash),/Settings/);
    assert.equal(await first.inputValue(),'A clearer dashboard');
    assert.equal(await page.locator('.navigator').evaluate(n=>n.getBoundingClientRect().top>=0),true);
    // Search/locale combination and visible count accuracy.
    await page.locator('#search').fill('onboarding');
    await page.locator('#locale').selectOption('en');
    assert.equal(await page.locator('.entry').count(),3);
    assert.equal(await page.locator('.navigator a').count(),1);
    assert.equal(await page.locator('.navigator small').innerText(),'3');
    await page.locator('#search').fill('');await page.locator('#locale').selectOption('');
    assert.equal(await page.locator('textarea').first().inputValue(),'A clearer dashboard');
    await page.locator('#filter').selectOption('dirty');
    assert.equal(await page.locator('.entry').count(),1);
    // Single submit writes supported source and exposes undo.
    await page.getByRole('button',{name:'Submit',exact:true}).click({force:true});
    await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('0 unsubmitted edits'));
    await page.locator('#filter').selectOption('all');
    const edited=page.locator('.entry').filter({has:page.locator('textarea')}).filter({hasText:'A clearer dashboard'});
    assert(fs.readFileSync(path.join(root,'cs.lproj/Localizable.strings'),'utf8').includes('A clearer dashboard') || fs.readFileSync(path.join(root,'en.lproj/Localizable.strings'),'utf8').includes('A clearer dashboard'));
    await edited.getByRole('button',{name:'Undo last applied edit'}).click({force:true});
    await page.waitForFunction(()=>!Array.from(document.querySelectorAll('textarea')).some(t=>t.value==='A clearer dashboard'));
    assert.equal(await page.locator('textarea').first().inputValue(),original);
    // Bulk direct submission and manual candidate queue.
    await page.locator('#locale').selectOption('en');
    const cards=page.locator('.entry');
    await cards.nth(0).locator('textarea').fill('Plan a brighter day');
    await cards.nth(1).locator('textarea').fill('Everything in one place');
    await page.getByRole('button',{name:'Submit all edits'}).click({force:true});
    await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('0 unsubmitted edits'));
    assert(fs.readFileSync(path.join(root,'en.lproj/Localizable.strings'),'utf8').includes('Plan a brighter day'));
    await page.locator('#locale').selectOption('source');
    await page.locator('textarea').fill('Start something good');
    await page.getByRole('button',{name:'Submit',exact:true}).click({force:true});
    await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('1 approved changes'));
    assert.equal(JSON.parse(fs.readFileSync(path.join(review,'changes.json'))).length,1);
    // Capture real editor at desktop and mobile sizes using synthetic data only.
    await page.locator('#locale').selectOption('en');
    await page.locator('#search').fill('');
    await page.getByRole('link',{name:/Onboarding/}).click({force:true});
    const dest=process.env.SCREENSHOT_DIR;
    if(dest){fs.mkdirSync(dest,{recursive:true});await page.screenshot({path:path.join(dest,'editor-desktop.png')});}
    await page.setViewportSize({width:390,height:844});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    const nav=await page.locator('.navigator').boundingBox(), entries=await page.locator('#entries').boundingBox();
    assert(nav.y+nav.height<=entries.y+1);
    await page.getByRole('link',{name:/Notifications/}).click({force:true});
    if(dest)await page.screenshot({path:path.join(dest,'editor-mobile.png')});
    assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
    console.log('PASS: real Chromium navigation, counts, filters, drafts, single/bulk/manual submission, undo, injection safety, mobile layout and no external requests.');
  }finally{
    if(browser)await browser.close();
    server.kill();await new Promise(r=>server.exitCode!==null?r():server.once('exit',r));
    fs.rmSync(base,{recursive:true,force:true});
  }
})().catch(e=>{console.error(e);process.exitCode=1});
