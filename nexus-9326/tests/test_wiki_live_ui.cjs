// node --test tests/test_wiki_live_ui.cjs — exercise the shipping JavaScript offline.
const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const html = fs.readFileSync(path.join(__dirname, '../nexus_resume/wiki_live.html'), 'utf8');
const source = html.split('<script>')[1].split('</script>')[0];
const event = {preventDefault() {}};

test('common references remain separate from arguments and open paired page proof',async()=>{
 const {render,get,mapLines}=await open();
 const state=snapshot(3,'done');
 state.edges=[];state.studies=[{id:'W1'},{id:'W2'}];
 const entry={page:5,url:'https://arxiv.org/pdf/2202.00001#page=5',excerpt:'page text'};
 const pair={source:'W1',target:'W2',kind:'bridge',direct:[],paths:[],checked:2,
   shared:[{id:'2212.12345',title:'Shared paper',left:entry,right:{...entry,page:8}}]};
 state.bibliography={deep:true,bridges:[pair],cross:[],checked:2};
 render(state,true);
 assert.equal(mapLines().length,1);assert.equal(get('nRelations').textContent,0);
 get('bridgeDialog').showModal=()=>{get('bridgeDialog').open=true};
 get('topics').children[0].onclick();
 assert.ok(get('bridgeDialog').open);
 assert.deepEqual(descend(get('bridgeProof')).filter(n=>n.tag==='a').map(n=>n.textContent),['PDF 5쪽 ↗','PDF 8쪽 ↗']);
 state.relations=[{source:'W2',target:'W1',kind:'supports',accepted:true}];
 render(state,true);
 assert.deepEqual(mapLines().map(l=>l.r.kind),['supports']);
});
const noop = () => {};

test('camera interpolates, retargets from the current frame, and respects reduced motion on both maps',()=>{
  const galaxy=fs.readFileSync(path.join(__dirname,'../nexus_resume/wiki_galaxy.html'),'utf8');
  for(const page of [source,galaxy]){
    const body=page.slice(page.indexOf('function mapMotion('),page.indexOf('const camera=mapMotion('));
    let t=0,frame,percent,reduced={matches:false};
    const win={requestAnimationFrame:f=>{frame=f;return 1},cancelAnimationFrame:()=>{frame=null},matchMedia:()=>reduced};
    const motion=new Function('window','performance',body+';return mapMotion;')(win,{now:()=>t});
    const point={id:'W1',sx:0,sy:20,r:5};
    let target=100;
    const render=()=>{point.sx=target;camera.place(point);percent=camera.percent()};
    const camera=motion(render,()=>[point],()=>1+target/100,'r');
    camera.begin(500,true);render();
    assert.equal(point.sx,0);
    t=250;frame();assert.equal(point.sx,50);assert.equal(percent,'150%');
    camera.begin(230);target=0;render();assert.equal(point.sx,50);
    t=310;frame();assert.ok(point.sx>0&&point.sx<50);
    t=500;frame();assert.equal(point.sx,0);assert.equal(percent,'100%');
    reduced.matches=true;camera.begin(450,true);target=90;render();assert.equal(point.sx,90);
  }
});
const ctx = new Proxy({
  measureText: s => ({width: s.length * 7}),
  createRadialGradient: () => ({addColorStop:noop})
}, {get: (o,k) => o[k] ?? noop});

function element(tag='div') {
  return {
    tag, value:'', textContent:'', style:{}, hidden:false, children:[], dataset:{},
    classList:{toggle:noop, add:noop, remove:noop}, clientWidth:880, clientHeight:520,
    focus:noop, setCustomValidity:noop,scrollIntoView:noop, getContext:()=>ctx, setAttribute:noop,addEventListener:noop,
    removeAttribute(k){delete this[k]}, replaceChildren(){this.children=[]},
    append(...children){this.children.push(...children)}
  };
}
function snapshot(seq, status, reads=1) {
  const nodes=[{id:'W1', title:'논문 A', authors:['Author'], year:2020, depth:0},
               {id:'W2', title:'논문 B', authors:['Another'], year:2021, depth:1}];
  const readings=nodes.slice(0,reads).map(n=>({linked_work:n.id, thesis:'주장', concepts:['조건'],
    points:[{label:'첫 쪽', claim:'근거', url:'https://example.org/paper'}]}));
  const edges=[{source:'W2',target:'W1',kind:'cites'}];
  const relations=reads===2?[{...edges[0],kind:'supports',accepted:true,rationale:'분석'}]:[];
  return {seq,status,seed:nodes[0].title,nodes,readings,edges,relations,events:[],spent:.2,label:'독해 중'};
}
async function open(example=true, initial=snapshot(0,'idle')) {
  const ids = new Map(Array.from(html.matchAll(/\bid="([^"]+)"/g), m => [m[1],element()]));
  const get = id=>ids.get(id);

  Object.assign(get('masterConsent'),{showModal(){this.open=true},close(){this.open=false}});
  get('expand').value='1';get('voicePanel').hidden=true;
  const tabs=['graph','wiki','relations','agents'].map(view=>({...element('button'),dataset:{view}}));
  const events={};
  const document={createElement:element, getElementById:get, addEventListener:(event,fn)=>{events[event]=fn},
    querySelectorAll:q=>q==='[data-view]'?tabs:[]};
  const calls=[];
  const routes={
    '/api/config':{csrf:'test',limit:10,spent:.2,demo:'/demo/index.html'},
    '/api/state?after=-1':initial,
    '/api/demo':snapshot(0,'done'),
    '/api/start':snapshot(1,'running'),
    '/api/stop':snapshot(3,'stopping'),
    '/api/chat':{answer:'답변 [1]',sources:[{id:'W1',title:'논문 A',claim:'문장',url:'javascript:void(0)'}]}
  };
  const fetch=async (url,options)=>{
    assert.ok(url in routes,url);calls.push({url,...options});
    const data=await routes[url];
    return {ok:!data.error,status:data.error?400:200,json:async()=>data};
  };
  const build=new Function('document','window','location','ResizeObserver','fetch','setTimeout',
    source.replace('clearSecrets();poll();','clearSecrets();')+'\nreturn {poll,render,file,arrange,mapLines,chooseModel,mapCatalog,apiStatus,workspaceView,applyMap};');
  const win={addEventListener:noop,innerWidth:1280,crypto:require('node:crypto').webcrypto};
  const app=build(document,win,{origin:'http://127.0.0.1'},
    class {observe(){}},fetch,noop);
  await app.poll();
  assert.ok(!calls.some(c=>c.url==='/api/demo'));
  if(example){
    await get('openExample').onclick();
    assert.equal(get('nPapers').textContent,2);
  }
  return {...app,get,calls,tabs,routes,events,win};
}

test('first launch has no papers, questions or example requests until explicit opt-in',async()=>{
  const {get,calls}=await open(false);
  for(const id of ['nPapers','nWiki','nRelations'])assert.equal(get(id).textContent,0);
  assert.equal(get('emptyMap').hidden,false);
  assert.equal(get('topic').value,'');
  get('dismiss').onclick();
  get('emptyStart').onclick();
  assert.equal(get('drawer').hidden,false);
  assert.equal(calls.length,2);
  await get('openExample').onclick();
  assert.equal(get('emptyMap').hidden,true);
  assert.equal(get('drawer').hidden,true);
  assert.equal(calls.filter(c=>c.url==='/api/demo').length,1);
  assert.equal(get('manage').hidden,false);
  assert.equal(get('manage').textContent,'예시 닫기');
  await get('manage').onclick();
  assert.equal(get('nPapers').textContent,0);
  assert.equal(calls.at(-1).url,'/api/state?after=-1');
});

test('existing research opens on restart without loading an example',async()=>{
  const {get}=await open(false,snapshot(1,'done'));
  assert.equal(get('nPapers').textContent,2);
  assert.equal(get('emptyMap').hidden,true);
  assert.equal(get('context').textContent,'완료');
  get('restart').onclick();
  await get('openExample').onclick();
  assert.equal(get('context').textContent,'예시 연구');
  await get('manage').onclick();
  assert.equal(get('context').textContent,'완료');
  assert.equal(get('emptyMap').hidden,true);
});

async function enable(app){
 app.routes['/api/config'].connected=true;app.apiStatus(true);
 app.get('masterSwitch').onclick();await app.get('grantMaster').onclick();
}

test('all submitted chat uses one approved model and can disable a category without guessing a phrase',async()=>{
 const app=await open(),{get,render,routes,calls,mapCatalog}=app;
 const s={...snapshot(7,'done'),run:'r1'};s.readings[0].category='실험 평가';render(s,true);
 await enable(app);
 for(const q of ['서지 정보 비활성화','"서지 정보" 비활성화','hide just the grey unread set']){
  routes['/api/chat/plan']={summary:'필터',runs:[],steps:[{op:'map',categories:['실험 평가']}]};
  get('question').value=q;await get('ask').onsubmit(event);
  assert.equal(JSON.parse(calls.filter(c=>c.url==='/api/chat/plan').at(-1).body).question,q);
  assert.ok(mapCatalog().hidden.includes('서지 정보'));
  assert.match(get('scopeCount').textContent,/표시 1.*원문 독해 1편/);
 }
 assert.doesNotMatch(html,/무료 검색|무료 근거 검색|OpenAI 1회|function commandFor|function mapInstruction/);
 assert.ok(!calls.some(c=>c.url==='/api/chat'));
});

test('new input cuts off a pending answer and a late reply cannot reapply its plan',async()=>{
 const app=await open(),{get,render,routes,calls,workspaceView}=app;
 render({...snapshot(1,'done'),run:'r1'},true);await enable(app);
 let finish;
 routes['/api/chat/plan']=new Promise(resolve=>{finish=resolve});
 routes['/api/chat/interrupt']={stopping:false};
 get('question').value='폭포형으로 보여줘';
 const old=get('ask').onsubmit(event);
 await new Promise(setImmediate);
 assert.equal(get('stopChat').hidden,false);
 get('question').value='아니다. 위로 뻗는 트리로';get('question').oninput();
 assert.equal(get('send').disabled,false);
 assert.equal(calls.some(c=>c.url==='/api/chat/interrupt'),false);
 routes['/api/chat/plan']={summary:'수정',runs:[],steps:[{op:'map',layout:'tree'}]};
 await get('ask').onsubmit(event);
 const [a,b,c]=calls.filter(c=>c.url.startsWith('/api/chat/')).map(c=>JSON.parse(c.body));
 assert.equal(a.turn,b.turn);assert.notEqual(b.turn,c.turn);
 assert.equal(c.previous,a.question);assert.equal(c.steering,true);
 assert.equal(workspaceView().layout,'tree');
 finish({summary:'늦은 응답',runs:[],steps:[{op:'map',layout:'years'}]});await old;
 assert.equal(workspaceView().layout,'tree');assert.equal(get('question').value,'');
 assert.equal(get('steerStatus').hidden,true);
});

test('redirect during a wiki write waits for recovery and discards remaining actions',async()=>{
 const app=await open(),{get,render,routes,calls,workspaceView}=app;
 const state=(seq,status)=>({...snapshot(seq,status),run:'r1',supervisor:{id:'self',parent:'r1'}});
 render(state(1,'done'),true);await enable(app);
 routes['/api/chat/plan']={summary:'조사',runs:[],steps:[{op:'research',run:'r1',ticket:'t'},{op:'map',layout:'years'}]};
 routes['/api/chat/research']=state(2,'running');routes['/api/chat/interrupt']={stopping:true};
 get('question').value='조사하고 연도순으로';await get('ask').onsubmit(event);
 get('question').value='그만하고 설정만 봐';await get('ask').onsubmit(event);
 render(state(3,'stopping'));
 const plans=()=>calls.filter(c=>c.url==='/api/chat/plan').map(c=>JSON.parse(c.body));
 assert.equal(plans().length,1);
 routes['/api/chat/plan']={summary:'대화',runs:[],steps:[{op:'explain',text:'설정'}]};
 render(state(4,'done'));await new Promise(setImmediate);
 assert.equal(plans().length,2);assert.equal(plans()[1].seq,4);
 assert.equal(plans()[1].previous,'조사하고 연도순으로');assert.notEqual(workspaceView().layout,'years');
});

test('stopping without a new message leaves a draft intact and never starts another request',async()=>{
 const app=await open(),{get,render,routes,calls}=app;
 render({...snapshot(2,'done'),run:'r1'},true);await enable(app);
 let release;routes['/api/chat/plan']=new Promise(r=>{release=r});
 routes['/api/chat/interrupt']={stopping:false};
 get('question').value='지금 뭘 볼까';const sent=get('ask').onsubmit(event);
 await new Promise(setImmediate);await get('stopChat').onclick();
 get('question').value='작성 중';release({error:'중단'});await sent;
 assert.equal(get('question').value,'작성 중');
 assert.equal(calls.filter(c=>c.url==='/api/chat/plan').length,1);
});

test('ambiguous requests carry clarification forward, never invent a history match',async()=>{
 const app=await open(),{get,render,routes,calls}=app;
 render({...snapshot(3,'done'),run:'r1'},true);await enable(app);
 routes['/api/chat/plan']={summary:'기록 선택',runs:[],steps:[{op:'ask',text:'1번과 2번 중 어느 연구인가요?'}]};
 get('question').value='지난 번에 보던 걸로 돌아가 줘';await get('ask').onsubmit(event);
 assert.ok(!calls.some(c=>c.url==='/api/history/open'));
 routes['/api/history/open']={...snapshot(4,'done'),run:'other'};
 routes['/api/chat/plan']={summary:'열기',runs:['other'],steps:[]};
 get('question').value='두 번째 것';await get('ask').onsubmit(event);
 const next=JSON.parse(calls.filter(c=>c.url==='/api/chat/plan').at(-1).body);
 assert.match(next.display.lastResult,/어느 연구/);
 assert.equal(JSON.parse(calls.find(c=>c.url==='/api/history/open').body).run,'other');
});

test('lookup displays candidates without sending a research command',async()=>{
 const app=await open(),{get,routes,calls}=app;
 await enable(app);
 routes['/api/chat/plan']={summary:'조회만',runs:[],steps:[{op:'lookup',hits:[{arxiv:'2501.12345',title:'Paper'}]}]};
 get('question').value='저장하지 않고 새 논문을 살펴봐';await get('ask').onsubmit(event);
 assert.ok(calls.some(c=>c.url==='/api/chat/plan'));
 assert.ok(!calls.some(c=>c.url==='/api/chat/research'));
 assert.ok(get('messages').children[0].children.some(n=>n.textContent.includes('추가하지 않았습니다')));
});

test('Korean speech handles unsupported devices, cancel, permission failure and final commands only',async()=>{
 const {get,win,render,calls}=await open();
 render({...snapshot(2,'done'),run:'before'},true);
 get('mic').onclick();
 assert.match(get('voiceStatus').textContent,/지원하지/);get('voiceClose').onclick();
 let rec,submitCount=0;
 win.webkitSpeechRecognition=class{start(){rec=this} abort(){this.onend()} stop(){this.onend()}};
 get('ask').requestSubmit=()=>{submitCount++};
 get('mic').onclick();assert.equal(rec,undefined);get('voiceStart').onclick();
 assert.equal(rec.lang,'ko-KR');assert.equal(rec.continuous,false);
 const result=(text,final=true)=>rec.onresult({results:[{isFinal:final,0:{transcript:text}}]});
 result('연구 기록',false);assert.equal(submitCount,0);
 result('연구 기록에서 딥시크 브이 사 점 일 다시 보여줘');
 assert.equal(submitCount,0);assert.match(get('question').value,/DeepSeek V4\.1/);
 get('question').value='';get('voiceStart').onclick();result('새로운 논문 가져와서 진행해봐');
 assert.equal(submitCount,0);assert.match(get('question').value,/새로운/);
 get('voiceStart').onclick();rec.onerror({error:'audio-capture'});
 assert.match(get('voiceStatus').textContent,/마이크가 없습니다/);
 get('voiceStart').onclick();rec.onerror({error:'not-allowed'});
 assert.match(get('voiceStatus').textContent,/권한/);
 get('voiceStart').onclick();get('voiceClose').onclick();result('지지만 보여줘');
 assert.equal(submitCount,0);assert.ok(!calls.some(r=>r.url==='/api/chat/research'));
});

test('chat routes a research command to the master with one opt-in, keeps the thread and reuses the key',async()=>{
 const {render,get,calls,routes,apiStatus}=await open();
 const state=(seq,status,run,id,n=1)=>({...snapshot(seq,status,n),run,supervisor:{id,parent:'r1',reply:status==='done'?{answer:'확인',sources:[]}:null}});
 routes['/api/config'].connected=true;apiStatus(true);
 render(state(3,'done','r1','old'),true);
 let grants=0;
 Object.assign(get('masterConsent'),{showModal(){grants++},close(){}});
 routes['/api/chat']={mode:'supervisor',sources:[],answer:'후속 연구를 찾습니다.'};
 routes['/api/chat/plan']={summary:'공개 조사',runs:[],steps:[{op:'research',run:'r1',ticket:'t'},{op:'map',layout:'years'}]};
 routes['/api/chat/research']=state(4,'running','r1','abc');
 get('question').value='최신에는 어떻게 진행되고 있지? 새로운 논문을 가져와서 진행해봐';
 await get('ask').onsubmit(event);
 assert.equal(grants,1);
 assert.ok(!calls.some(c=>c.url==='/api/chat/research'));
 await get('grantMaster').onclick();
 let req=JSON.parse(calls.at(-1).body);
 assert.equal(req.confirm,'supervise-current-edition');assert.equal(req.ticket,'t');
 assert.equal(req.approval,'10');assert.ok(!('key' in req));
 assert.equal(get('send').disabled,true);
 render(state(5,'done','r2','abc',2));
 assert.equal(get('send').disabled,false);assert.equal(get('nWiki').textContent,2);
 assert.match(get('messages').children[0].children[1].textContent,/위키 갱신 완료/);
 assert.equal(get('yearFilter').value,'');
 routes['/api/chat/plan']={summary:'근거 확인',runs:[],steps:[{op:'answer',reply:{answer:'검증된 한계',sources:[]}}]};
 get('question').value='이번엔 그 결과의 한계도 확인해줘';
 await get('ask').onsubmit(event);
 req=JSON.parse(calls.filter(c=>c.url==='/api/chat/plan').at(-1).body);
 assert.equal(req.display.layout,'years');
 assert.equal(req.run,'r2');assert.match(req.previous,/새로운 논문/);
 assert.equal(grants,1);assert.equal(get('messages').children.length,2);
 assert.equal(get('chatKey'),undefined);
});

test('master interprets the entire utterance before legacy shortcuts and composes on the actual union',async()=>{
 const {get,render,routes,calls,apiStatus,mapCatalog}=await open();
 routes['/api/config'].connected=true;apiStatus(true);
 const s={...snapshot(3,'done'),run:'r1'};s.readings[0].category='실험 평가';
 render(s,true);
 Object.assign(get('masterConsent'),{showModal(){},close(){}});
 get('masterSwitch').onclick();await get('grantMaster').onclick();
 const union={...s,run:null,studies:[{id:'W1',run:'a'},{id:'W2',run:'b'}]};
 union.nodes=union.nodes.map(n=>({...n,origins:['a','b']}));
 routes['/api/history/combined']=union;
 routes['/api/chat/plan']={summary:'자료 정리',runs:['a','b'],steps:[
  {op:'map',categories:['서지 정보'],layout:'years',off:['tags']},{op:'style',nodeSize:130,zoom:'in'}]};
 const q='연구 기록에서 두 묶음을 겹쳐서, 읽기는 나중으로 남긴 쪽만 출간 시점에 따라 펼쳐 줘';
 get('question').value=q;await get('ask').onsubmit(event);
 const body=JSON.parse(calls.find(c=>c.url==='/api/chat/plan').body);
 assert.equal(body.question,q);assert.equal(body.display.view,'graph');assert.ok(!('key' in body));
 assert.equal(calls.some(c=>c.url==='/api/history'||c.url==='/api/chat'),false);
 assert.equal(get('nodeSize').value,'130');
 assert.equal(mapCatalog().layout,'years');assert.ok(mapCatalog().hidden.includes('실험 평가'));
 routes['/api/chat/plan']={summary:'화면 설정',runs:[],steps:[{op:'map',layout:'tree'}]};
 get('question').value='서지 정보만 보고싶어';await get('ask').onsubmit(event);
 const next=JSON.parse(calls.filter(c=>c.url==='/api/chat/plan').at(-1).body);
 assert.deepEqual(next.studies,['a','b']);assert.equal(next.display.layout,'years');
 assert.equal(next.display.zoom,125);assert.equal(mapCatalog().layout,'tree');
});

test('start requires opt-in, strips filename, clears key, and tracks a job to completion', async()=>{
  const {get,calls,render,file,tabs}=await open();
  assert.doesNotMatch(source,/localStorage|indexedDB|innerHTML|document\.cookie/);
  for(const key of source.matchAll(/sessionStorage\.setItem\((.*?)\)\s*\}/g))assert.match(key[1],/^'(?:nexus-model',model.id|nexus-tab',handle|nexus-effort-'\+model.id,\$\('effort'\).value)$/);
  file(new File(['%PDF-'], 'private-name.pdf'));
  get('key').value='fake-only';
  await get('setup').onsubmit(event);
  assert.equal(calls.at(-1).url,'/api/demo');
  get('approved').checked=true;
  await get('setup').onsubmit(event);
  const submission=calls.at(-1);
  assert.equal(submission.url,'/api/start');
  assert.equal(submission.headers['X-Nexus-Token'],'test');
  assert.equal(submission.body.get('pdf').name,'paper.pdf');
  assert.equal(submission.body.get('approval'),'10');
  assert.equal(submission.body.get('focus'),'auto');
  assert.equal(submission.body.get('expansions'),'0');
  assert.equal(submission.body.get('key'),'fake-only');
  assert.equal(get('key').value,'');
  assert.equal(get('approved').checked,false);
  assert.equal(get('job').hidden,false);
  render(snapshot(2,'running',2));
  render(snapshot(1,'running',1)); // A late response must not erase newer work.
  assert.equal(get('nWiki').textContent,2);
  assert.equal(get('nRelations').textContent,1);
  tabs[1].onclick();get('list').children[1].onclick();
  assert.equal(get('paper').hidden,false);
  tabs[2].onclick();
  assert.equal(get('list').children[1].children[0].textContent,'지지');
  render({...snapshot(3,'done',2),result:'/result/run/index.html',download:'/download/run'});
  assert.equal(get('result').href,'/result/run/index.html');
  assert.equal(get('stop').hidden,true);
  assert.equal(get('restart').hidden,false);
});

test('failed upload clears key, stop prevents repeated requests, result links stay local', async()=>{
  const {get,file,routes,render}=await open();
  file(new File(['%PDF-'], 'sample.pdf'));
  routes['/api/start']={error:'형식 오류'};
  get('key').value='bad';get('approved').checked=true;
  await get('setup').onsubmit(event);
  assert.equal(get('key').value,'');
  assert.equal(get('formError').textContent,'형식 오류');
  render(snapshot(2,'running'));
  await get('stop').onclick();
  assert.equal(get('stop').disabled,true);
  render({...snapshot(4,'cancelled'),result:'//other.example.invalid/',download:'javascript:alert(1)'});
  assert.equal(get('download').hidden,true);
  assert.equal(get('result').hidden,true);
});

test('no question goes to a local fallback before permission or after disconnect',async()=>{
 const app=await open(),{get,calls,apiStatus,routes}=app;
 get('question').value='기준 논문은?';await get('ask').onsubmit(event);
 assert.ok(get('masterConsent').open);assert.equal(get('question').value,'기준 논문은?');
 get('cancelMaster').onclick();
 assert.ok(!calls.some(c=>c.url.includes('/api/chat')));
 await enable(app);
 routes['/api/chat/plan']={summary:'확인',runs:[],steps:[{op:'explain',text:'설명'}]};
 await get('ask').onsubmit(event);
 assert.equal(calls.filter(c=>c.url==='/api/chat/plan').length,1);
 apiStatus(false);get('question').value='안녕';await get('ask').onsubmit(event);
 assert.equal(calls.filter(c=>c.url.includes('/api/chat')).length,1);
 assert.ok(get('masterConsent').open);
});

test('broad research sends arXiv link and selected expansion count only after reapproval',async()=>{
  const {get,calls}=await open();
  get('arxiv').value='https://arxiv.org/abs/1706.03762v2';
  get('key').value='synthetic';get('approved').checked=true;
  get('focus').value='all';get('focus').onchange();
  assert.equal(get('expandGroup').hidden,false);
  assert.equal(get('approved').checked,false);
  get('expand').value='2';get('approved').checked=true;
  await get('setup').onsubmit(event);
  const {body}=calls.at(-1);
  assert.equal(body.get('focus'),'all');
  assert.equal(body.get('expansions'),'2');
  assert.equal(body.get('link'),'https://arxiv.org/abs/1706.03762v2');
  assert.equal(body.has('pdf'),false);
});

function stepState(seq){
  const state=snapshot(seq,'done');
  state.run='web-abc';
  state.steps={round:2, prior:0, added:1, selected:[state.nodes[0]], why:'선정 사유',
    options:[{...state.nodes[1],why:'비교할 주장이 있습니다.'}],
    change:'대조 1건 추가',previous:'/result/prior/index.html'};
  return state;
}

test('follow-up is tied to one edition, chosen paper and a fresh, masked approval',async()=>{
  const {get,calls,render,routes}=await open();
  render(stepState(4));
  assert.equal(get('steps').hidden,false);
  assert.equal(get('stepChange').textContent,'대조 1건 추가');
  assert.equal(get('previousResult').href,'/result/prior/index.html');
  assert.equal(get('stepChoices').children[0].children[0].textContent,'논문 A');
  get('stepKey').value='old';get('stepApprove').checked=true;
  get('nextFocus').value='W2';get('nextFocus').onchange();
  assert.equal(get('stepKey').value,'');
  assert.equal(get('stepApprove').checked,false);
  assert.equal(get('candidateInfo').children[1].textContent,'비교할 주장이 있습니다.');
  assert.match(get('candidateInfo').children[2].textContent,/직접 인용/);
  render(stepState(5));
  assert.equal(get('nextFocus').value,'W2');
  get('stepKey').value='chosen';
  await get('stepForm').onsubmit(event);
  assert.equal(calls.at(-1).url,'/api/demo');
  routes['/api/continue']=snapshot(6,'running',2);
  get('stepApprove').checked=true;
  await get('stepForm').onsubmit(event);
  const request=calls.at(-1);
  assert.equal(request.url,'/api/continue');
  assert.equal(request.headers['X-Nexus-Token'],'test');
  assert.deepEqual(JSON.parse(request.body),{key:'chosen',approval:'10',focus:'W2',run:'web-abc'});
  assert.equal(get('stepKey').value,'');
  assert.equal(get('stepApprove').checked,false);
  assert.equal(get('steps').hidden,true);
});

test('automatic follow-up resets secrets even when refused and never offers exhausted options',async()=>{
  const {get,calls,render,routes}=await open();
  render(stepState(1));
  routes['/api/continue']={error:'비용 한도'};
  get('stepKey').value='auto-once';get('stepApprove').checked=true;
  await get('stepForm').onsubmit(event);
  assert.equal(JSON.parse(calls.at(-1).body).focus,'auto');
  assert.equal(get('stepError').textContent,'비용 한도');
  assert.equal(get('stepKey').value,'');
  assert.equal(get('stepApprove').checked,false);
  const end=stepState(2);end.run='web-def';end.steps.options=[];
  render(end);
  assert.equal(get('stepForm').hidden,true);
  assert.equal(get('noMore').hidden,false);
});

test('reconstructed replay supports local reading history without enabling paid actions',async()=>{
  const {get,calls,routes}=await open();
  routes['/api/replay']={...snapshot(0,'done',2),events:[
    {seq:1,phase:'read',papers:1,notes:1,pairs:0,label:'독해 노트 추가',detail:'논문 A'},
    {seq:7,phase:'done',papers:2,notes:2,pairs:1,label:'완료',detail:'종료'}
  ]};
  await get('replay').onclick();get('skip').onclick();
  assert.equal(get('playTick').textContent,'2 / 2');
  assert.equal(get('mode'),undefined);
  assert.equal(get('steps').hidden,true);
  const count=calls.length;
  get('readStart').onclick();
  const action=()=>get('article').children.find(n=>n.className==='trail').children.at(-1);
  assert.equal(action().children[0].disabled,true);
  action().children[1].onclick();
  assert.equal(get('article').children[1].textContent,'논문 B');
  action().children[0].onclick();
  assert.equal(get('article').children[1].textContent,'논문 A');
  assert.equal(calls.length,count);
  await get('back').onclick();
  assert.equal(get('nPapers').textContent,0);
  assert.equal(get('emptyMap').hidden,false);
  assert.equal(calls.at(-1).url,'/api/state?after=-1');
});

test('post-run review is distinct from recorded frames even when event sequence numbers skip',async()=>{
  const {get,routes}=await open();
  const study=snapshot(0,'done',2);
  const entries=Array.from({length:194},(_,i)=>({seq:i+3,phase:'compare',papers:2,notes:2,pairs:72,label:'비교 중'}));
  entries.push({...entries.at(-1),seq:197,phase:'review',label:'제출 전 추가 근거 검토'});
  const pairs=Array.from({length:72},(_,i)=>({...study.relations[0],accepted:i<5}));
  routes['/api/replay']={...study,events:entries,relations:pairs,result:'/reviewed/index.html'};
  await get('replay').onclick();
  assert.equal(get('playAudit').hidden,true);
  get('skip').onclick();
  assert.equal(get('playTick').textContent,'195 / 195');
  assert.equal(get('playProgress').value,195);
  assert.match(get('playAudit').textContent,/194건.*추가 검토 1건.*72쌍 중 5쌍.*67쌍/);
  assert.match(get('playResult').textContent,/추가 검토/);
  assert.equal(get('playResult').href,'/reviewed/index.html');
  assert.equal(get('nRelations').textContent,5);
});

function fitState(seq,status='done',fits=[]){
  return {...stepState(seq),status,phase:'fit',label:'논문 대조',fits};
}
const fitRecord={
  title:'새 논문',verdict:'partial',reason:'방법의 일부만 겹칩니다.',
  uses:['대조군 점검'],limits:['연구 대상이 다릅니다.'],challenge:'다른 사례에서는 성립하지 않습니다.',
  sources:[{id:'W1',title:'논문 A',claim:'기존 연구 근거',label:'2쪽',url:'https://example.org/p#page=2'},
    {id:'W9',title:'새 논문',claim:'새 근거',label:'3쪽',url:'javascript:alert(1)'}],
  report:'/fit/'+'a'.repeat(64)+'.json'
};
function uploadFit(get,files=[new File(['%PDF-'],'private-upload.pdf')]){
  get('fitFile').onchange({target:{files}});
}
const descend=node=>[node,...node.children.flatMap(descend)];

test('file picker snapshots a live FileList before clearing it',async()=>{
 const {get,render}=await open();render(stepState(4));
 const files=[new File(['%PDF-'],'test.pdf')];
 Object.defineProperty(get('fitFile'),'value',{set(){files.length=0}});
 uploadFit(get,files);
 assert.equal(files.length,0);assert.equal(get('fitFileLabel').textContent,'test.pdf');
});

test('declined options disappear in the same edition and reappear on reopening',async()=>{
 const {get,render}=await open();
 render(stepState(4));assert.equal(get('nextFocus').children.length,2);
 render({...stepState(5),excluded:['W2']});assert.equal(get('stepForm').hidden,true);
 render({...stepState(6),excluded:[]});assert.equal(get('stepForm').hidden,false);
 assert.equal(get('nextFocus').children.length,2);
});

test('exclusive argument layers cannot leak bibliographic lines in year view',async()=>{
 const {mapLines,render,applyMap}=await open();
 const s=snapshot(3,'done',2);
 s.nodes.push({...s.nodes[1],id:'W3'});s.edges.push({source:'W3',target:'W1',kind:'cites'});
 render(s);assert.equal(mapLines().length,2);
 applyMap({op:'map',kinds:['supports'],layout:'years',off:['index','shared','bridge','hold']});
 assert.deepEqual(mapLines().map(l=>l.r.kind),['supports']);
 applyMap({op:'map',reset:true});assert.equal(mapLines().length,2);
});

test('document-level drop stages a PDF without billing and preserves it across intents',async()=>{
 const {events,get,calls,render}=await open();
 const drop={preventDefault:noop,stopPropagation:noop,dataTransfer:{types:['Files'],files:[new File(['%PDF-'],'work.pdf')]}};
 events.dragenter(drop);assert.equal(get('dropCover').hidden,false);
 events.drop(drop);assert.equal(get('fileLabel').textContent,'work.pdf');
 assert.equal(get('approved').checked,false);
 render(stepState(1),true);
 events.drop(drop);assert.equal(get('fitFileLabel').textContent,'work.pdf');
 assert.equal(get('fitApprove').checked,false);
 get('useSeed').onclick();assert.equal(get('fileLabel').textContent,'work.pdf');
 assert.equal(get('setup').hidden,false);
 assert.ok(calls.every(call=>call.method==='GET'));
});

test('year groups keep undated papers separate, galaxy keeps simulated positions',async()=>{
 const {get,arrange}=await open();
 const rows=[{id:'a',year:2025},{id:'b',year:2021},{id:'c',year:2025},{id:'d'}];
 const [a,b,c,d]=rows,points=arrange('years',rows,[],a).coords;
 assert.equal(points.get(a).x,points.get(c).x);
 assert.notEqual(points.get(a).y,points.get(c).y);
 assert.ok(points.get(b).x<points.get(a).x&&points.get(a).x<points.get(d).x);
 assert.equal(arrange('galaxy',rows,[],a).coords.size,0);
 assert.equal(arrange('radial',rows,[],a).coords.get(a).x,0);
 for(const m of ['years','radial','galaxy'])get(m).onclick();
});
test('folder search requires one approval and sends no filenames',async()=>{
 const {get,calls,events,routes}=await open();
 routes['/api/collection']=snapshot(1,'running');
 const files=[new File(['%PDF-a'],'One.pdf'),new File(['%PDF-b'],'Two.pdf'),new File(['x'],'unrelated.txt')];
 events.drop({preventDefault:noop,stopPropagation:noop,dataTransfer:{types:['Files'],files}});
 assert.match(get('fileCount').textContent,/2편 선택/);
 get('fileSearch').value='One';get('fileSearch').oninput();
 assert.equal(get('fileShelf').children.length,1);
 get('key').value='fake';get('approved').checked=true;
 await get('setup').onsubmit(event);
 assert.ok(calls.every(c=>c.method==='GET'));
 get('collectionOK').checked=true;
 await get('setup').onsubmit(event);
 assert.equal(calls.at(-1).url,'/api/collection');
 const data=calls.at(-1).body;
 assert.equal(data.get('paper0').name,'paper.pdf');assert.equal(data.get('paper1').name,'paper.pdf');
 assert.equal(data.get('paper2'),null);assert.equal(data.get('confirm'),'build-new-collection');
});
test('refreshes stale CSRF but does not submit against a changed cap',async()=>{
 const {get,calls,routes,file}=await open();file(new File(['%PDF-a'],'a.pdf'));
 routes['/api/config']={limit:25,csrf:'new',spent:1};get('key').value='fake';get('approved').checked=true;
 await get('setup').onsubmit(event);
 assert.ok(calls.every(c=>c.method==='GET'));
 assert.match(get('formError').textContent,/한도/);
 get('key').value='fake';get('approved').checked=true;
 await get('setup').onsubmit(event);
 assert.equal(calls.at(-1).headers['X-Nexus-Token'],'new');
 assert.equal(calls.at(-1).body.get('approval'),'25');
});
test('layout switches keep directions, put roots below children, and do not double up lines',async()=>{
 const {render,get,mapLines,arrange}=await open();
 const study=snapshot(2,'done',2);
 study.edges.push({source:'W1',target:'W2',kind:'related'});
 render(study);
 get('switches').children[0].onclick();
 const lines=mapLines();assert.equal(lines.length,1);assert.equal(lines[0].r.kind,'supports');
 const {a,b}=lines[0];
 assert.equal(a.id,'W2');assert.equal(b.id,'W1');
 const f=arrange('fall',[a,b],lines,b),t=arrange('tree',[a,b],lines,b);
 assert.ok(f.coords.get(a).y>f.coords.get(b).y);
 assert.ok(t.coords.get(a).y<t.coords.get(b).y);
 for(const key of ['tree','fall','radial'])get(key).onclick();
 assert.equal(mapLines()[0].r.source,'W2');
});

test('a plan uses explicit approval, with no stale title, PDF or URL in the payload',async()=>{
 const {get,calls,file}=await open();
 file(new File(['%PDF-'],'sample.pdf'));get('planMode').onclick();
 get('topic').value='KV memory experiment';get('key').value='fixture';get('approved').checked=true;
 await get('setup').onsubmit(event);
 const body=calls.at(-1).body;
 assert.equal(body.get('mode'),'plan');assert.equal(body.get('topic'),'KV memory experiment');
 assert.equal(body.get('pdf'),null);assert.equal(body.get('link'),null);
});

test('paired quotes, citation directions and individual challenge records remain inspectable',async()=>{
 const {get,tabs,render}=await open();
 const s=snapshot(2,'done',2);
 const point={claim:'본문의 해석',label:'4쪽',quote:'We challenge this assumption.',position:12,url:'https://example.org/'};
 s.relations[0].expanded_points={source:point,target:{...point,quote:'We propose a method.'}};
 s.relations[0].decisions=[{role:'referee',reason:'근거 있음',challenge:'다른 모집단은 미검증'}];
 render(s);
 tabs[2].onclick();
 const all=()=>descend(get('list'));
 assert.equal(all().filter(n=>n.tag==='blockquote').length,2);
 assert.equal(all().filter(n=>n.tag==='mark').length,2);
 all().find(n=>n.className==='titleLink').onclick();
 descend(get('article')).find(n=>n.textContent==='인용 1').onclick();
 assert.ok(descend(get('article')).some(n=>n.textContent==='이 논문을 인용한 후속 연구 1편'));
 tabs[3].onclick();
 all().find(n=>n.dataset.role==='referee').onclick();
 assert.ok(all().some(n=>n.textContent.includes('다른 모집단은 미검증')));
});

test('adding a fit candidate needs a separate explicit approval bound to this report',async()=>{
 const {get,routes,render,calls}=await open();
 render(fitState(2,'done',[{...fitRecord,linked_work:'W9',document_sha256:'f'.repeat(64)}]));
 const fields=descend(get('fitReports'));
 const form=fields.find(n=>n.className==='admission');
 fields.find(n=>n.className==='admitKey').value='sample';
 const count=calls.length;
 await form.onsubmit(event);
 assert.equal(calls.length,count);
 fields.find(n=>n.className==='admitApprove').checked=true;
 routes['/api/admit']={...snapshot(3,'running'),phase:'admit'};
 await form.onsubmit(event);
 assert.equal(calls.at(-1).url,'/api/admit');
 assert.equal(calls.at(-1).body.get('report'),fitRecord.report);
 assert.equal(calls.at(-1).body.get('confirm'),'add');
 assert.equal(calls.at(-1).body.get('run'),'web-abc');
});

test('additional PDF is opt-in per file, validates its edition and keeps the study chat during assessment',async()=>{
  const {get,calls,render,routes,apiStatus}=await open();
  assert.equal(get('fitBar').hidden,true);
  render(stepState(1));
  assert.equal(get('fitOpen').hidden,false);
  await enable({get,calls,render,routes,apiStatus});
  routes['/api/chat/plan']={summary:'질문',runs:[],steps:[{op:'explain',text:'분석'}]};
  get('question').value='기존 근거는?';
  await get('ask').onsubmit(event);
  apiStatus(false);get('fitOpen').onclick();
  assert.equal(get('fitPanel').hidden,false);
  get('fitKey').value='stale';get('fitApprove').checked=true;
  uploadFit(get);
  assert.equal(get('fitKey').value,'');
  assert.equal(get('fitApprove').checked,false);
  get('fitKey').value='fit-only';
  await get('fitForm').onsubmit(event);
  assert.ok(!calls.some(c=>c.url==='/api/fit'));
  get('fitApprove').checked=true;
  routes['/api/fit']=fitState(2,'running');
  await get('fitForm').onsubmit(event);
  const req=calls.at(-1);
  assert.equal(req.url,'/api/fit');
  assert.equal(req.headers['X-Nexus-Token'],'test');
  assert.equal(req.method,'POST');
  assert.equal(req.body.get('key'),'fit-only');
  assert.equal(req.body.get('run'),'web-abc');
  assert.equal(req.body.get('approval'),'10');
  assert.equal(req.body.get('pdf').name,'paper.pdf');
  assert.equal(get('fitKey').value,'');
  assert.equal(get('fitApprove').checked,false);
  assert.equal(get('fitForm').hidden,true);
  assert.equal(get('fitStatus').hidden,false);
  assert.equal(get('stop').textContent,'논문 대조 중지');
  render(fitState(3,'done',[fitRecord]));
  assert.equal(get('messages').children.length,1);
  assert.equal(get('fitStatus').hidden,true);
  assert.equal(get('nWiki').textContent,1);
  const card=get('fitReports').children[0],items=descend(card);
  assert.equal(card.open,true);
  assert.equal(items.filter(n=>n.tag==='a').length,2);
  assert.equal(items.find(n=>n.download).href,fitRecord.report);
  assert.equal(items.find(n=>n.tag==='a').href,fitRecord.sources[0].url);
  assert.ok(items.some(n=>n.textContent==='부분 관련'));
  for(const text of [fitRecord.reason,...fitRecord.uses,...fitRecord.limits,fitRecord.challenge]){
    assert.ok(items.some(n=>n.textContent===text));
  }
  render(fitState(4,'done',[fitRecord]));
  render(fitState(2,'running'));
  assert.equal(get('fitReports').children[0],card);
  items.find(n=>n.tag==='button').onclick();
  assert.equal(get('paper').hidden,false);
  assert.equal(get('fitPanel').hidden,true);
});

test('invalid, duplicate and failed comparisons clear credentials and leave prior trusted reports available',async()=>{
  const {get,routes,render,calls}=await open();
  render(fitState(1,'done',[fitRecord]));
  get('fitToggle').onclick();
  const prev=calls.length;
  for(const bad of [[{name:'paper.pdf',size:16*1024*1024+1}],[{name:'paper.txt',size:3}],[{},{}]]){
    uploadFit(get,bad);
    assert.match(get('fitError').textContent,/16 MiB/);
    await get('fitForm').onsubmit(event);
  }
  assert.equal(calls.length,prev);
  uploadFit(get);
  get('fitKey').value='one-time';get('fitApprove').checked=true;
  routes['/api/fit']={error:'이미 대조한 PDF입니다.'};
  await get('fitForm').onsubmit(event);
  assert.match(get('fitError').textContent,/이미 대조/);
  assert.equal(get('fitKey').value,'');
  assert.equal(get('fitApprove').checked,false);
  render(fitState(2,'running',[fitRecord]));
  render({...fitState(3,'done',[fitRecord]),error:'대조를 중지했습니다.'});
  assert.equal(get('fitError').textContent,'대조를 중지했습니다.');
  assert.equal(get('fitReports').children.length,1);
  render(fitState(4,'done',[fitRecord,{...fitRecord,title:'후속 논문',report:'//untrusted.example.org/file'}]));
  assert.equal(get('fitReports').children.length,2);
  const latest=descend(get('fitReports').children[0]);
  assert.ok(latest.some(n=>n.textContent==='후속 논문'));
  assert.equal(latest.some(n=>n.download),false);
  get('fitAgain').onclick();uploadFit(get);get('fitKey').value='expired';get('fitApprove').checked=true;
  render({...stepState(5),run:'web-next'});
  assert.equal(get('fitReports').children.length,0);
  assert.equal(get('fitPanel').hidden,true);
  assert.equal(get('fitKey').value,'');
  assert.equal(get('fitApprove').checked,false);
});
