'use strict';

const $ = id => document.getElementById(id);
const ids = new Map(questions.map(q => [q.id, q]));
const storageKey = 'uni.gas.midterm2.v1';
function readProgress() {
  try { return JSON.parse(localStorage.getItem(storageKey) || '{}') || {}; }
  catch { return {}; }
}
const saved = readProgress();
const learned = new Set((Array.isArray(saved.learned) ? saved.learned : []).filter(n => ids.has(n)));
let scope = ['all', 'first', 'new'].includes(saved.scope) ? saved.scope : 'new';
let selected = ids.has(saved.selected) ? saved.selected : 25;
let mode = 'read';
let deck = [], cardIndex = 0, flipped = false, test = null;
let modeAnchor = false;
const exams = saved.exams && typeof saved.exams === 'object' && !Array.isArray(saved.exams) ? saved.exams : {};
const mobile = matchMedia('(max-width:700px)');
const groupStarts = [
  [1, 'Վիճակի պարամետրեր և գազի օրենքներ'], [4, 'Առաջին օրենք և ջերմունակություն'],
  [10, 'Թերմոդինամիկական պրոցեսներ'], [14, 'Գազային հոսքի հավասարումներ'],
  [22, 'Ձայնի արագություն և Մախի թիվ'], [25, 'Հոսքուղիներ և սապլո'],
  [30, 'Ջերմային շարժիչների ցիկլեր'], [36, 'Ջերմափոխանցում և նմանություն']
];
function groupName(n) { return groupStarts.findLast(([from]) => from <= n)[1]; }
function inScope(id) { return scope === 'all' || (scope === 'new' ? id >= 25 : id <= 24); }
function pool() { return questions.filter(q => inScope(q.id)); }
function persist() {
  try { localStorage.setItem(storageKey, JSON.stringify({scope, selected, learned: [...learned], exams})); } catch {}
}
function shuffled(items) {
  const copy = items.slice();
  for (let i = copy.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}
function norm(text) {
  return text.toLocaleLowerCase('hy').normalize('NFKC').replaceAll('և', 'եւ')
    .replace(/փողրակ|ծայրափողակ|սապլո/g, 'սապլո').replace(/բրայթոն/g, 'բրայտոն')
    .replace(/հեմֆրի/g, 'գեմֆրի').replace(/ֆուրիե/g, 'ֆուրյե');
}
function jump(id, scroll = true) {
  modeAnchor = scroll;
  if (location.hash === '#q' + id) { route(); }
  else { location.hash = 'q' + id; }
}
function focusReader() {
  const title = $('reader').querySelector('h2');
  if (!title) return;
  title.tabIndex = -1;
  title.focus({preventScroll:true});
  if ($('workspace').getBoundingClientRect().top < 0 || mobile.matches) {
    $('workspace').scrollIntoView({block:'start'});
  }
}
function bar() {
  const list = pool();
  const n = list.filter(q => learned.has(q.id)).length;
  $('progress-fill').style.width = (100 * n / list.length) + '%';
  $('progress-text').textContent = n + ' / ' + list.length;
  $('progress-text').setAttribute('aria-label', 'Սովորած է ' + n + ' հարց՝ ' + list.length + '-ից');
  $('scope').value = scope;
  for (const key of ['read','cards','test','exam']) {
    const el = $('mode-' + key);
    if (mode === key) el.setAttribute('aria-current','page');
    else el.removeAttribute('aria-current');
  }
  $('mode-read').href = '#q' + selected;
  $('sidebar').hidden = mode !== 'read';
  $('desk').classList.toggle('practice', mode !== 'read');
}
function renderList() {
  const terms = norm($('search').value.trim()).split(/\s+/).filter(Boolean);
  const result = pool().filter(q => terms.every(word => norm(q.id + ' ' + q.title + ' ' + groupName(q.id)).includes(word)));
  $('bank-count').textContent = String(result.length);
  let previous = '', html = '';
  for (const q of result) {
    const name = groupName(q.id);
    if (name !== previous) { html += '<h3>' + name + '</h3>'; previous = name; }
    html += '<a class="qlink" href="#q'+q.id+'"'+(q.id===selected?' aria-current="page"':'')+'><span class="qnum">'+q.id+'</span><span>'+q.title+'</span>'+
      (learned.has(q.id)?'<span class="qdone" aria-label="Սովորած">✓</span>':'')+'</a>';
  }
  $('question-list').innerHTML = html || '<div class="none">Հարց չի գտնվել։ <button class="btn" data-do="clear">Մաքրել որոնումը</button></div>';
}
function markButton(q) {
  return '<button class="btn" data-do="mark" data-number="'+q.id+'" aria-pressed="'+learned.has(q.id)+'">'+
    (learned.has(q.id)?'✓ Սովորած է':'Նշել որպես սովորած')+'</button>';
}
function locateCurrent() {
  const nav = $('question-list'), active = nav.querySelector('[aria-current]');
  if (!active || !$('bank').open) return;
  const item = active.getBoundingClientRect(), frame = nav.getBoundingClientRect();
  if (item.top < frame.top || item.bottom > frame.bottom) nav.scrollTop += item.top - frame.top - frame.height / 3;
}
function writtenAnswer(q) {
  if (!q.plan) return '<div class="answer">'+q.body+'</div>';
  const steps = q.plan.map((title,i) =>
    '<li><button data-do="section" data-i="'+i+'">'+title+'</button></li>').join('');
  return '<p class="lead">'+q.lead+'</p>'+
    '<details class="plan"><summary>Պատասխանի կարճ պլան</summary><ol>'+steps+'</ol></details>'+
    '<div class="answer written">'+q.body+'</div>';
}
function sources(q) {
  if (!q.sources) return '<a class="source" href="../Գազադինամիկա_միջանկյալ_1.html#questions">Առաջին միջանկյալի գրավոր պատասխանները ↗</a>';
  return '<div class="sources">Դասագիրք '+q.sources.map(([topic,page]) =>
    '<a class="source" href="../Ջերմադինամիկա_և_ջերմափոխանցում_ՀԱՅ.pdf#page='+page+'">Թեմա '+topic+' ↗</a>'
  ).join('')+'</div>';
}
function readQuestion() {
  const q = ids.get(selected), items = pool(), pos = items.findIndex(x => x.id === q.id);
  $('reader').innerHTML =
    '<div class="qmeta"><span class="qtag">Հարց '+q.id+'</span><span>'+groupName(q.id)+'</span>'+
    (q.plan?'<button class="print-answer" data-do="print">Տպել պատասխանը</button>':'')+'</div><h2>'+q.title+'</h2>'+
    writtenAnswer(q)+
    '<div class="answer-footer">'+markButton(q)+'<div class="actions"><button class="btn square" data-do="prev" aria-label="Նախորդ հարցը" '+(pos===0?'disabled':'')+'>←</button>'+
    '<button class="btn" data-do="next" '+(pos===items.length-1?'disabled':'')+'>Հաջորդ հարցը →</button></div></div>'+
    sources(q);
  renderList();
  locateCurrent();
}
function restartDeck(random = false) {
  const list = pool();
  deck = random ? shuffled(list) : list;
  cardIndex = random ? 0 : Math.max(0, deck.findIndex(q => q.id === selected));
  flipped = false;
}
function renderCard() {
  if (!deck.length) restartDeck();
  const q = deck[cardIndex], [prompt, options, explanation] = q.practice;
  $('reader').innerHTML = '<div class="qmeta"><span class="qtag">Քարտ '+(cardIndex+1)+' / '+deck.length+'</span><a href="#q'+q.id+'">Հարց '+q.id+' ↗</a></div>'+
    '<div class="cardface"><span class="card-kicker">'+(flipped?'Պատասխան':'Հիշիր պատասխանը')+'</span><h2>'+(flipped?options[0]:prompt)+'</h2>'+
    (flipped?'<p>'+explanation+'</p>':'')+'</div><div class="actions"><button class="btn primary" data-do="flip">'+
    (flipped?'Դիտել հարցը':'Բացել պատասխանը')+'</button>'+markButton(q)+'</div><div class="answer-footer"><button class="btn" data-do="shuffle">Խառնել քարտերը</button>'+
    '<div class="actions"><button class="btn square" data-do="card-prev" aria-label="Նախորդ քարտը">←</button><button class="btn" data-do="card-next">Հաջորդ քարտը →</button></div></div>';
}
function startTest() {
  const selectedQuestions = shuffled(pool()).slice(0, 5);
  test = {items:selectedQuestions.map(q => ({q, options:shuffled(q.practice[1]), pick:null})), index:0};
  renderTest();
}
function renderTest() {
  if (!test) {
    const labels = {new:'25–41', first:'1–24', all:'1–41'};
    $('reader').innerHTML='<div class="qmeta"><span class="qtag">Ինքնաստուգում</span><span>Հարցեր '+labels[scope]+'</span></div><h2>Ստուգիր գիտելիքդ</h2>'+
      '<p class="lead">Պատասխանիր ընտրված բաժնի 5 պատահական հարցի։ Յուրաքանչյուր ընտրությունից հետո կտեսնես պատասխանի բացատրությունը։</p>'+
      '<button class="btn primary" data-do="start">Սկսել թեստը →</button>';
    return;
  }
  if (test.index >= test.items.length) {
    const missed = test.items.filter(x => x.pick !== x.q.practice[1][0]);
    $('reader').innerHTML='<div class="qmeta"><span class="qtag">Թեստն ավարտված է</span></div><h2>Քո արդյունքը</h2><p class="score">'+(test.items.length-missed.length)+' / '+test.items.length+'</p>'+
      (missed.length?'<h3>Կրկնելու հարցեր</h3><ul class="review-list">'+missed.map(x=>'<li><a href="#q'+x.q.id+'">Հարց '+x.q.id+'․ '+x.q.title+'</a></li>').join('')+'</ul>':'<p>Բոլոր պատասխանները ճիշտ են։</p>')+
      '<button class="btn primary" data-do="start">Նոր թեստ</button>';
    return;
  }
  const item = test.items[test.index], [prompt, options, explanation] = item.q.practice;
  const answered = item.pick !== null, right = item.pick===options[0];
  const choices = item.options.map((option,i)=>{
    const correct = answered && option===options[0], wrong = answered && option===item.pick && !correct;
    return '<button class="choice '+(correct?'correct':wrong?'wrong':'')+'" data-do="choose" data-i="'+i+'" '+(answered?'disabled':'')+'>'+
      (correct?'✓ ':wrong?'× ':'')+option+'</button>';
  }).join('');
  $('reader').innerHTML='<div class="qmeta"><span class="qtag">Թեստ · '+(test.index+1)+' / '+test.items.length+'</span><span>Հարցաշարի № '+item.q.id+'</span></div>'+
    '<h2>'+prompt+'</h2><div class="choices">'+choices+'</div>'+
    (answered?'<div class="feedback" role="status"><b>'+(right?'Ճիշտ պատասխան։':'Ճիշտ պատասխանն է՝ '+options[0]+'։')+'</b><p>'+explanation+'</p></div>'+
      '<div class="answer-footer"><button class="btn primary" data-do="test-next">'+(test.index+1===test.items.length?'Տեսնել արդյունքը':'Հաջորդը →')+'</button></div>':'');
}
function examForScope() {
  const exam = exams[scope];
  return exam && Array.isArray(exam.ids) && exam.ids.length === 3 &&
    exam.ids.every(n => ids.has(n) && inScope(n)) && exam.drafts && typeof exam.drafts === 'object' ? exam : null;
}
function drawExam() {
  const grouped = new Map();
  for (const q of pool()) {
    const key = groupName(q.id);
    if (!grouped.has(key)) grouped.set(key, []);
    grouped.get(key).push(q.id);
  }
  const numbers = shuffled([...grouped.values()]).slice(0, 3).map(group => shuffled(group)[0]);
  exams[scope] = {ids:numbers, drafts:{}, checked:false};
  persist();
  renderExam();
  focusReader();
}
function renderExam() {
  const exam = examForScope();
  if (!exam) {
    $('reader').innerHTML = '<div class="qmeta"><span class="qtag">Գրավոր փորձ</span></div><h2>Երեք հարցով քննատոմս</h2>'+
      '<p class="lead">Գրիր երեք տարբեր թեմաների հարցերի պատասխանները, ապա համեմատիր հարթակի պատասխանների հետ։ Գրառումները պահվում են այս դիտարկիչում։</p>'+
      '<button class="btn primary" data-do="draw-exam">Ստանալ քննատոմս →</button>';
    return;
  }
  let html = '<div class="qmeta"><span class="qtag">Գրավոր փորձ</span></div><h2>Քո քննատոմսը</h2>';
  for (const n of exam.ids) {
    const q = ids.get(n);
    html += '<section class="exam-question"><h3><label for="draft-'+n+'">'+n+'․ '+q.title+'</label></h3>'+
      '<textarea rows="4" id="draft-'+n+'" data-draft="'+n+'" placeholder="Գրիր պատասխանդ…"></textarea>'+
      (exam.checked?'<details class="sample"><summary>Համեմատել գրավոր պատասխանի հետ</summary>'+
        writtenAnswer(q)+'</details>':'')+'</section>';
  }
  html += '<div class="answer-footer">'+(exam.checked?
    '<button class="btn" data-do="edit-exam">Շարունակել գրելը</button><button class="btn" data-do="draw-exam">Փոխարինել նոր քննատոմսով →</button>':
    '<button class="btn primary" data-do="check-exam">Ստուգել պատասխաններս</button>')+'</div>';
  $('reader').innerHTML = html;
  for (const n of exam.ids) $('draft-'+n).value = typeof exam.drafts[n] === 'string' ? exam.drafts[n] : '';
}
$('reader').addEventListener('input', event => {
  const field = event.target;
  if (!field.matches('textarea[data-draft]')) return;
  const exam = examForScope();
  if (exam && exam.ids.includes(Number(field.dataset.draft))) {
    exam.drafts[field.dataset.draft] = field.value;
    persist();
  }
});
function route() {
  const hash = location.hash.slice(1);
  if (hash === 'workspace' && $('reader').childElementCount) return;
  const id = Number(/^q(\d+)$/.exec(hash)?.[1]);
  mode = ['cards','test','exam'].includes(hash)?hash:'read';
  if (mode==='read') {
    if (ids.has(id)) {
      if (!inScope(id)) { scope = id<25 ? 'first' : 'new'; deck=[]; test=null; }
      selected=id;
    } else if (!inScope(selected)) selected=pool()[0].id;
  }
  bar();
  if (mode==='cards') renderCard();
  else if (mode==='test') renderTest();
  else if (mode==='exam') renderExam();
  else readQuestion();
  if (modeAnchor) { modeAnchor=false; focusReader(); }
  persist();
}
$('search').addEventListener('input',renderList);
$('scope').addEventListener('change',()=>{
  scope=$('scope').value;
  deck=[];test=null;$('search').value='';
  if (!inScope(selected)) selected=pool()[0].id;
  if (mode==='read') { history.replaceState(null,'','#q'+selected); }
  route();
});
document.addEventListener('click', e=>{
  const el=e.target.closest('[data-do]');
  if (!el) {
    const link=e.target.closest('a[href^="#q"], .modes a, .plate');
    if (link && !e.metaKey && !e.ctrlKey && !e.shiftKey && e.button===0) {
      if (mobile.matches) $('bank').open=false;
      if (link.classList.contains('qlink') || link.classList.contains('plate')) modeAnchor=true;
      if (link.hash===location.hash) { e.preventDefault(); route(); }
    }
    return;
  }
  switch(el.dataset.do) {
    case 'print': window.print();break;
    case 'section': {
      const section=el.closest('.plan').nextElementSibling.querySelectorAll('h3')[Number(el.dataset.i)];
      section.tabIndex=-1;
      section.focus({preventScroll:true});
      section.scrollIntoView({block:'start'});
      break;
    }
    case 'clear': $('search').value='';renderList();$('search').focus();break;
    case 'mark': {
      const n=Number(el.dataset.number);
      if (learned.has(n)) learned.delete(n);else learned.add(n);
      persist();bar();
      el.setAttribute('aria-pressed',String(learned.has(n)));
      el.textContent=learned.has(n)?'✓ Սովորած է':'Նշել որպես սովորած';
      if (mode==='read') renderList();
      break;
    }
    case 'prev': case 'next': {
      const list=pool(), pos=list.findIndex(q=>q.id===selected)+(el.dataset.do==='next'?1:-1);
      if (list[pos]) jump(list[pos].id);break;
    }
    case 'shuffle': restartDeck(true);renderCard();break;
    case 'flip': flipped=!flipped;renderCard();$('reader').querySelector('[data-do="flip"]').focus({preventScroll:true});break;
    case 'card-prev': case 'card-next':
      cardIndex=(cardIndex+deck.length+(el.dataset.do==='card-next'?1:-1))%deck.length;
      flipped=false;renderCard();$('reader').querySelector('[data-do="'+el.dataset.do+'"]').focus({preventScroll:true});break;
    case 'draw-exam': drawExam();break;
    case 'edit-exam': case 'check-exam': {
      const exam = examForScope();
      if (exam) {
        exam.checked = el.dataset.do==='check-exam';persist();renderExam();
        if (exam.checked) {
          const first = $('reader').querySelector('.sample');
          first.open=true;first.querySelector('summary').focus();
        } else $('reader').querySelector('textarea').focus();
      }
      break;
    }
    case 'start': startTest();focusReader();break;
    case 'choose': {
      const item=test?.items[test.index];if (!item || item.pick!==null) break;
      item.pick=item.options[Number(el.dataset.i)];renderTest();
      $('reader').querySelector('[data-do="test-next"]').focus({preventScroll:true});break;
    }
    case 'test-next': if (test?.items[test.index]?.pick!=null) {test.index++;renderTest();focusReader();}break;
  }
});
mobile.addEventListener('change',()=>{$('bank').open=!mobile.matches;});
$('bank').open=!mobile.matches;
window.addEventListener('hashchange', route);

// Longitudinal section of a Laval nozzle in its isentropic transonic regime.
function drawNozzle() {
  const canvas=$('nozzle'), ctx=canvas.getContext('2d');
  if (!ctx) return;
  const scale=2;canvas.width=480*scale;canvas.height=160*scale;ctx.scale(scale,scale);
  const cy=76, throat=215, start=40, end=442;
  function radius(x) {
    if(x<=throat) {const u=(throat-x)/(throat-start);return 14+31*(1-Math.cos(Math.PI*u))/2;}
    const u=(x-throat)/(end-throat);return 14+45*(1-Math.cos(Math.PI*u))/2;
  }
  function path(frac,offset=0) {
    ctx.beginPath();
    for(let x=start;x<=end;x+=2) {const y=cy+frac*radius(x)+offset;if(x===start)ctx.moveTo(x,y);else ctx.lineTo(x,y);}
  }
  const tint=ctx.createLinearGradient(start,0,end,0);
  tint.addColorStop(0,'#bad2ae24');tint.addColorStop(.6,'#b9d0ae35');tint.addColorStop(1,'#bad2ae17');
  path(-1);for(let x=end;x>=start;x-=2)ctx.lineTo(x,cy+radius(x));ctx.closePath();ctx.fillStyle=tint;ctx.fill();
  ctx.strokeStyle='#d7b56c99';ctx.lineWidth=.7;ctx.setLineDash([3,4]);
  for(const x of [start,throat,end]){ctx.beginPath();ctx.moveTo(x,cy-radius(x)-8);ctx.lineTo(x,cy+radius(x)+9);ctx.stroke();}
  ctx.setLineDash([]);
  for(const f of [-.68,-.34,0,.34,.68]){path(f);ctx.lineWidth=f===0?1.25:.85;ctx.strokeStyle=f===0?'#e0c28c':'#b2d2bc';ctx.stroke();}
  for(const f of [-1,1]){path(f);ctx.lineWidth=2;ctx.strokeStyle='#f6e1b4';ctx.stroke();path(f,4*f);ctx.lineWidth=.7;ctx.strokeStyle='#e0c896';ctx.stroke();}
  for(const x of [94,throat,353]){ctx.beginPath();ctx.moveTo(x-5,cy-3);ctx.lineTo(x+1,cy);ctx.lineTo(x-5,cy+3);ctx.lineWidth=1.5;ctx.strokeStyle='#efcf94';ctx.stroke();}
  ctx.fillStyle='#e1e6d5';ctx.font='12px monospace';ctx.textAlign='center';
  for(const [x,caption] of [[75,'M < 1'],[throat,'M = 1'],[409,'M > 1']])ctx.fillText(caption,x,cy+radius(x)+20);
}
drawNozzle();
route();
