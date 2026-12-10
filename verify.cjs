'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=cert=>fs.readFileSync(`dist/${cert.toLowerCase()}/index.html`,'utf8');
function runtime(cert,{storage=new Map(),now=1700000000000}={}){
 const page=html(cert),bank=JSON.parse(page.match(/<script id="bank" type="application\/json">([\s\S]*?)<\/script>/)[1]);
 const code=page.match(/<script>([\s\S]*?)<\/script>/)[1];const nodes={},listeners={},winListeners={};
 const node=id=>nodes[id]??={value:id==='count'?(cert==='CCDV-F'?'70':'60'):'',textContent:id==='bank'?JSON.stringify(bank):'',innerHTML:'',classList:{contains:()=>false,toggle(){},add(){}},querySelectorAll:()=>[],setAttribute(){},click(){}};
 const document={hidden:false,documentElement:{lang:'pt-BR'},getElementById:node,querySelectorAll:()=>[],querySelector:()=>null,addEventListener:(name,fn)=>listeners[name]=fn,body:{classList:{contains:()=>false,toggle(){},add(){}}},createElement:()=>node('created')};
 const ctx={document,window:{addEventListener:(name,fn)=>winListeners[name]=fn},localStorage:{getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v)},Date:class extends Date{static now(){return now}},URL,Blob,console,structuredClone,setInterval(){},setTimeout(){},confirm:()=>true};
 vm.createContext(ctx);vm.runInContext(code+`\nthis.test={getBank:()=>bank,getSession:()=>session,getHistory:()=>history,start,home,resume:()=>{view='quiz';renderQuiz()},go,finish,clockTick,questionTime,elapsedTime,formatTime,isCorrect,validQuestion,quotas,score,checkedScore,exampleBank,importFile,persist,questionText,getLocale:()=>locale,changeLocale:value=>{locale=value;applyLocale();onLocaleChange()},t,KEY};`,ctx);
 return {t:ctx.test,ctx,node,document,advance:ms=>now+=ms,get now(){return now},storage,hide:()=>{document.hidden=true;listeners.visibilitychange()},show:()=>{document.hidden=false;listeners.visibilitychange()},unload:()=>winListeners.pagehide()};
}
for(const cert of ['CCDV-F','CCAR-F']){
 const r=runtime(cert),t=r.t;assert.equal(t.getBank().length,150);assert(t.getBank().every(t.validQuestion));
 for(const q of t.getBank())for(const value of [q.question,q.explanation,...q.options])for(const lang of ['pt','en','es'])assert(value[lang]?.trim(),`${q.id} ${lang}`);
 assert.equal(new Set(t.getBank().map(q=>q.id)).size,150);
 for(const n of [15,30,cert==='CCDV-F'?70:60])for(let run=0;run<15;run++){
  t.start(n,'study');const s=t.getSession();assert.equal(s.n,n);assert.equal(new Set(s.questions.map(q=>q.id)).size,n);assert.equal(t.checkedScore(),0);
  t.quotas(n).forEach((quota,d)=>assert.equal(s.questions.filter(q=>q.domain===d+1).length,quota));
 }
 t.start(15,'study');r.advance(10000);t.clockTick();assert.equal(t.elapsedTime(),10000);assert.equal(t.questionTime(0),10000);
 t.go(1);r.advance(5000);t.go(0);r.advance(2000);assert.equal(t.questionTime(0),12000);assert.equal(t.questionTime(1),5000);assert.equal(t.elapsedTime(),17000);
 t.home();r.advance(20000);assert.equal(t.elapsedTime(),17000);t.resume();r.advance(3000);assert.equal(t.elapsedTime(),20000);
 r.hide();r.advance(30000);assert.equal(t.elapsedTime(),20000);r.show();r.advance(1000);assert.equal(t.elapsedTime(),21000);
 const qids=t.getSession().questions.map(q=>q.id).join();t.changeLocale('es');assert.equal(t.t('Tempo de estudo'),'Tiempo de estudio');assert.equal(t.getSession().questions.map(q=>q.id).join(),qids);assert.equal(t.elapsedTime(),21000);t.changeLocale('en');assert.equal(t.t('Seu tempo'),'Your time');t.changeLocale('pt');
 t.getSession().questions.forEach((q,i)=>{t.getSession().answers[i]=q.correct.slice();t.getSession().checked[i]=true});assert.equal(t.score(),15);assert.equal(t.checkedScore(),15);
 t.finish();const first=t.getHistory()[0];assert.equal(first.durationMs,21000);assert.equal(first.questionTimes[0].ms,16000);assert.equal(first.questionTimes[1].ms,5000);assert.equal(first.questionTimes[2].ms,null);r.advance(10000);assert.equal(t.elapsedTime(),21000);
 t.start(15,'study');r.advance(5000);t.clockTick();r.unload();const loaded=runtime(cert,{storage:r.storage,now:r.now+60000});assert.equal(loaded.t.elapsedTime(),5000);loaded.t.resume();loaded.advance(1000);assert.equal(loaded.t.elapsedTime(),6000);
 t.start(15,'study');t.finish();t.start(30,'study','errors');assert.equal(t.getSession().n,15);t.start(30,'study','3');assert(t.getSession().questions.every(q=>q.domain===3));
 t.start(cert==='CCDV-F'?70:60,'exam');const exam=t.getSession();assert.equal(exam.deadline-exam.started,7200000);r.advance(1000);t.go(1);r.advance(2000);r.hide();r.advance(5000);assert.equal(t.elapsedTime(),8000);assert.equal(t.questionTime(1),2000);r.show();r.advance(1000);t.finish();assert.equal(exam.durationMs,9000);assert.equal(exam.timing.totalMs,4000);
 t.start(cert==='CCDV-F'?70:60,'exam');r.advance(7205000);t.clockTick();assert(t.getSession().finished);assert.equal(t.getSession().durationMs,7200000);assert.equal(t.getHistory()[0].durationMs,7200000);assert(t.getHistory()[0].questionTimes[0].ms<=7200000);
 assert.equal(t.formatTime(3661000),'01:01:01');assert.equal(t.formatTime(null),'Não medido');
 // Legacy sessions retain answers and mark newly introduced timing as partial.
 const legacy={...t.getSession(),finished:false,mode:'study',answers:{0:['0']}};delete legacy.timing;delete legacy.durationMs;legacy.questions=legacy.questions.map(q=>{const copy=structuredClone(q);delete copy.question.es;delete copy.explanation.es;copy.options.forEach(o=>delete o.es);return copy});r.storage.set(t.KEY,JSON.stringify({session:legacy,history:[]}));const old=runtime(cert,{storage:r.storage,now:r.now});assert.equal(old.t.getSession().answers[0][0],'0');assert(old.t.getSession().timing.partial);assert(old.t.getSession().questions[0].question.es);assert.equal(old.t.questionTime(0),null);
}
(async()=>{
 const r=runtime('CCDV-F'),t=r.t;const q=structuredClone(t.getBank()[0]);q.id='custom-001';q.question.pt='<script>alert(1)</script>';
 const file=data=>({target:{files:[{size:1000,text:async()=>JSON.stringify(data)}]}});const envelope=questions=>({format:'claude-study-lab-bank',version:2,certification:'CCDV-F',questions});
 await t.importFile(file(envelope([q])));assert.equal(t.getBank().length,151);assert(r.node('importMsg').textContent.includes('1 perguntas'));
 await t.importFile(file(envelope([q])));assert.equal(t.getBank().length,151);
 await t.importFile(file({...envelope([q]),certification:'CCAR-F'}));assert.equal(t.getBank().length,151);
 const invalid=structuredClone(q);invalid.id='invalid';invalid.correct=['missing'];assert(!t.validQuestion(invalid));await t.importFile(file(envelope([invalid])));assert.equal(t.getBank().length,151);
 await t.importFile(file(envelope([q,q])));assert(r.node('importMsg').textContent.includes('IDs repetidos'));
 const multi=t.getBank().find(q=>q.correct.length>1);assert(!t.isCorrect(multi,[multi.correct[0]]));assert(t.isCorrect(multi,multi.correct.slice()));assert(!t.isCorrect(multi,[...multi.correct,'other']));
 const legacy=structuredClone(q);legacy.id='legacy';delete legacy.question.es;delete legacy.explanation.es;legacy.options.forEach(o=>delete o.es);assert(t.validQuestion(legacy));
 const examples=t.exampleBank();assert(examples.questions.some(q=>q.correct.length===2));assert(examples.questions.every(t.validQuestion));
 const en=runtime('CCAR-F',{storage:new Map([['claude-study-lab-language','en']])});assert.equal(en.t.getLocale(),'en');assert.equal(en.t.t('Nesta pergunta'),'This question');
 for(const lang of ['pt','es','en']){t.changeLocale(lang);const rendered=t.questionText(t.getBank()[0].question);assert(rendered.includes(t.getBank()[0].question.en));if(lang==='en')assert(!rendered.includes('class="translation"'));else{assert(rendered.includes(t.getBank()[0].question[lang]));assert(rendered.includes('class="translation"'))}}
 const copy=Object.fromEntries(fs.readFileSync('ui-translations.txt','utf8').trim().split('\n').map(line=>{const [pt,en,es]=line.split('|');assert(pt&&en&&es);return[pt,{en,es}]}));
 for(const match of fs.readFileSync('app.js','utf8').matchAll(/\bt\('([^']+)'\)/g))assert(copy[match[1]],'Missing UI translation: '+match[1]);
 for(const cert of ['CCDV-F','CCAR-F']){const page=html(cert);assert(page.includes('ES — Español'));assert(page.includes('PT — Português'));assert(page.includes('EN — English'));assert(!/<script[^>]+src=/.test(page));}
 console.log('PASS: 300 questions in PT/EN/ES; UI translations; quotas; scoring; total/question timers; revisits; hidden/home pause; reload; deadline; legacy sessions; import validation; independent certification storage.');
})().catch(error=>{console.error(error);process.exitCode=1});
