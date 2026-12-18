// Run with node --test tests/test_wiki_ui.cjs. Synthetic data, no browser or network.
// The tiny DOM below drives the shipping page's controls. It does not check pixels.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const html = fs.readFileSync(path.join(__dirname, '../nexus_resume/wiki.html'), 'utf8');
const script = html.split('<script>')[1].split('</script>')[0];
function openStudy(study, hash = '') {
  const ids = new Map();
  const get = id => ids.get(id);
  const window = {addEventListener(name, callback) { this[name] = callback }};
  const location = {
    get hash() { return hash },
    set hash(value) { hash = value.startsWith('#') ? value : '#' + value; window.hashchange?.() },
  };
  class Element {
    constructor(tag) {
      this.tagName = tag.toUpperCase();
      this.children = [];
      this.className = this.value = this.content = '';
      this.attrs = {};
      this.dataset = {};
      this.style = {setProperty(key, value) { this[key] = value }};
      this.classList = {
        contains: k => this.className.split(' ').includes(k),
        add: k => { if (!this.classList.contains(k)) this.className += ' ' + k },
        toggle: (k, add) => {
          if (add) this.classList.add(k);
          else this.className = this.className.split(' ').filter(x => x !== k).join(' ');
        },
      };
    }
    set id(v) { ids.set(v, this) }
    get textContent() { return this.content + this.children.map(n => n.textContent).join('') }
    set textContent(v) { this.content = String(v); this.children = [] }
    setAttribute(k, v) { this.attrs[k] = String(v) }
    getAttribute(k) { return this.attrs[k] }
    append(...nodes) {
      for (const n of nodes) {
        if (typeof n === 'string') this.content += n;
        else { n.parentElement = this; this.children.push(n) }
      }
    }
    replaceChildren(...children) { this.textContent = ''; this.append(...children) }
    contains(el) { return el === this || this.children.some(c => c.contains(el)) }
    querySelectorAll(q) {
      const j = q.indexOf(' ');
      if (j !== -1) return this.querySelectorAll(q.slice(0, j)).flatMap(c => c.querySelectorAll(q.slice(j+1)));
      const passes = c => q.startsWith('.') ? c.classList.contains(q.slice(1)) :
        q === '[data-key]' ? 'key' in c.dataset : c.tagName === q.toUpperCase();
      return this.children.flatMap(c => [...(passes(c) ? [c] : []), ...c.querySelectorAll(q)]);
    }
    querySelector(q) { return this.querySelectorAll(q)[0] }
    focus() { document.activeElement = this }
    click() { if (!this.disabled) this.onclick?.({target: this}) }
  }
  const document = {
    body: new Element('body'), getElementById: get, addEventListener() {},
    createElement: t => new Element(t), createElementNS: (_, t) => new Element(t),
  };
  for (const [, tag, id] of html.matchAll(/<(\w+) [^>]*?\bid="([^"]+)"/g)) {
    const e = new Element(tag);
    e.id = id;
    document.body.append(e);
  }
  get('archive').textContent = JSON.stringify(study);
  const run = new Function('document', 'window', 'location', 'matchMedia', 'requestAnimationFrame', 'localStorage',
    script + '\nreturn {select, registry, get active(){return active}, get tab(){return tab}}');
  const app = run(document, window, location, () => ({matches:false}), () => {}, {getItem: () => '[]'});
  app.get = get;
  app.route = hash => { location.hash = hash };
  return app;
}

function fixture(size, linkCount = 180) {
  const nodes = Array.from({length: 54}, (_, i) => ({
    id: 'W'+i, title: '연구 '+i, authors: ['Test '+i], year: 1970+i, depth: i % 3
  }));
  const categories = ['기본 이론','연구 방법','관점 대조','후속 연구'];
  const concepts = ['쟁점','증명','논증','모델의 성능'];
  const readings = nodes.slice(0,size).map((n,i) => ({
    title:n.title, linked_work:n.id, id:'note-'+i, category:categories[i%4], concepts:[concepts[(i+1)%4]],
    author:n.authors[0], edition:'공개본', chunks:i%3+1, points:[{label:'1쪽',claim:'주장 '+i}]
  }));
  const kinds = ['supports','complements','extends','qualifies','refutes','contrasts','reports','unresolved'];
  const relations = [];
  for (let gap=1; gap<size && relations.length<linkCount; gap++) {
    for (let j=0; j+gap<size && relations.length<linkCount; j++) {
      const source = readings[j], target = readings[j+gap], index = relations.length;
      const edge = {
        source:source.linked_work, target:target.linked_work, source_point:0, target_point:0,
        expanded_points:{source:source.points[0],target:target.points[0]},
        kind:kinds[index%8], rationale:'추론', review:'검토 의견', basis:'직접 인용',
        decision:{accepted:true,reason:'검토 의견',challenge:'조건'}, cited:true, named:true, accepted:index%8!==7
      };
      // A referee approved the proposal, but the host could not verify the named target.
      if (index === 4) {
        edge.named = edge.accepted = false;
        edge.previous = {...edge};
      }
      relations.push(edge);
    }
  }
  return {
    version:4, topic:'연구 질문', graph:{nodes,edges:[],seed:'W0'}, readings, relations,
    pair_count:size*(size-1)/2, ontology:{categories,concepts},
    tasks:[{label:'실행',done:size,total:nodes.length,detail:'설명'}],
    coverage:nodes.map((g,i)=>({id:g.id,status:i<size?'read':i%2===0?'failed':'pending',reason:'현재 상태'})),
  };
}

test('open earlier editions without a matrix or a graph overlay', () => {
  for (const version of [2,3]) {
    const app = openStudy({...fixture(2),version});
    assert.equal(app.get('view').querySelectorAll('.matrixSheet').length,0);
    for (const tab of ['argument','citation','wiki','trace','inbox']) {
      app.get(tab).click();
      assert.equal(app.tab,tab);
    }
  }
});

test('route from the graph overlay, ordinary tabs and the wiki to the same selected relation', () => {
  const study = fixture(8);
  study.wiki = {'relations/relation-3.md':'# 위키 문서\n\n비교 근거'};
  const app = openStudy(study, '#galaxy');
  app.route('#argument:edge:2'); assert.equal(app.active,'argument:edge:2');
  for (const tab of ['coverage','citation','wiki','trace','inbox','argument']) {
    app.get(tab).click(); assert.equal(app.tab,tab);
  }
  app.route('#ontology');
  app.get('detail').querySelector('.tags button').click();
  assert.ok(app.get('view').querySelector('.matrixSheet'));
  app.route('#wiki:relations/relation-3.md');
  app.get('detail').querySelector('.tags button').click();
  assert.equal(app.tab,'argument'); assert.equal(app.active,'argument:edge:2');
});

test('show separate paper counts, evidence records and read failures at several densities', () => {
  for (const size of [0,1,4,46]) {
    const data = fixture(size), app = openStudy(data), view = app.get('view');
    app.route('#tasks');
    assert.equal(view.querySelector('progress').value,size);
    app.route('#coverage');
    assert.equal(view.querySelectorAll('.readState').length,54);
    view.querySelectorAll('.scope button')[2].click();
    assert.equal(view.querySelectorAll('.readState').length,data.coverage.filter(r=>r.status==='failed').length);
    app.route('#argument');
    assert.equal(view.querySelectorAll('.mark').length,data.relations.length);
    for (const id of app.registry.keys()) app.select(id,false);
  }
});

test('expose literal role prompts, serial and parallel execution and multi-act evidence without double counting', () => {
  const data = fixture(8);
  data.prompts = [
    {role:'plan',label:'연구 계획',mode:'직렬',objective:'질문 확인',prompt:'<plan>\n1. 질문을 확인하세요.'},
    {role:'read',label:'원문 독해',mode:'병렬',objective:'근거 추출',prompt:'원문과 근거를 대조하세요.'},
  ];
  data.trace = [{node:'plan',label:'분류 체계',detail:'범주 검토'}];
  data.relations[2].act_audit = {acts:['선행 연구 인용','조건 제시'],label:'발화 확인',reason:'구간을 분리했습니다.',challenge:'대상 범위'};
  const app = openStudy(data, '#tasks'), view = app.get('view'), detail = app.get('detail');
  view.querySelectorAll('.traceTabs button')[1].click();
  assert.equal(app.active,'prompts');
  assert.deepEqual(view.querySelectorAll('.promptCard pre').map(p=>p.textContent),data.prompts.map(p=>p.prompt));
  assert.match(view.textContent,/병렬/);
  view.querySelectorAll('.traceTabs button')[2].click();
  assert.equal(app.active,'step:0'); assert.match(detail.textContent,/범주 검토/);
  app.route('#argument:edge:2');
  assert.match(detail.querySelector('.actNote').textContent,/선행 연구 인용 · 조건 제시/);
  assert.equal(view.querySelectorAll('.mark').length,data.relations.length);
});

test('respect the host verdict, filter a dense matrix and switch to a walk without losing the pair', () => {
  const app = openStudy(fixture(46),'#argument:edge:4'), view = app.get('view');
  const count = () => view.querySelectorAll('.mark').length;
  const filter = key => view.querySelectorAll('.types button').find(b=>b.dataset.kind===key).click();
  assert.equal(app.active,'argument:edge:4');
  assert.match(app.get('detail').textContent,/제안된 관계/);
  assert.equal(view.querySelectorAll('.held').length,23);
  filter('accepted'); assert.equal(count(),157);
  filter('refutes'); assert.equal(count(),21);
  filter('unresolved'); assert.equal(count(),23);
  filter(''); assert.equal(count(),180);
  const category = view.querySelector('select');
  category.value = '기본 이론'; category.onchange();
  assert.ok(count()>0 && count()<180);
  app.route('#argument:edge:2');
  app.get('detail').querySelector('.jump').click();
  assert.equal(app.active,'argument:edge:2');
  assert.ok(view.querySelectorAll('.wire').length>0);
  app.route('#paper:W3'); assert.equal(app.tab,'citation');
  app.route('#read:note-5:main'); assert.equal(app.active,'read:note-5:main');
});
