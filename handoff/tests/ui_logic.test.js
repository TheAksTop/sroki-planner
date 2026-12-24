'use strict';
// Test the real app.js event handlers and render output in a minimal DOM harness.
// This covers UI behavior and storage, not real layout or browser accessibility.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const C=require('../src/model'),R=require('../src/risk');
class Element {
  constructor(id){this.id=id; this.dataset={};this.value='';this.innerHTML='';this.hidden=false;this.open=false;this.textContent='';this.events={};this.isConnected=true;this.classList={toggle:()=>{}};}
  addEventListener(type,cb){this.events[type]=cb;}
  setAttribute(){}removeAttribute(){}focus(){}showModal(){this.open=true;}close(){this.open=false;}
}
const mainIds=['#task-dialog','#task-form','#nav-count','#subject-nav','#today-label','#page-content','#filtered-list','#results-count','#toast','#task-title','#task-id','#task-subject','#task-date','#task-priority','#task-description','#task-error','#delete-task','#dialog-title','#close-dialog','#cancel-dialog','#confirm-dialog','#cancel-delete','#confirm-delete','#search-input','#subject-filter','#risk-form','#risk-task','#risk-days','#risk-hours','#risk-parallel','#risk-result','#risk-error'];
const elements=Object.fromEntries(mainIds.map(id=>[id,new Element(id)]));
const events={};const store={};let nextId=0;
const document={querySelector:s=>elements[s]||null,querySelectorAll:()=>[],activeElement:elements['#page-content'],addEventListener:(t,f)=>events[t]=f};
const window={DeadlineCore:C,DeadlineRisk:R,crypto:{randomUUID:()=>String(++nextId)},scrollTo:()=>{}};
const localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v};
const context=vm.createContext({document,window,localStorage,Date,Intl,console,setTimeout:()=>0,clearTimeout:()=>{},queueMicrotask:fn=>fn()});
vm.runInContext(fs.readFileSync(require.resolve('../src/app.js'),'utf8'),context);
const $=s=>elements[s];const click=(dataset={},id='',match=false)=>events.click({target:{closest:()=>({dataset,id,matches:()=>match})},preventDefault(){}});
const search=q=>events.input({target:{id:'search-input',value:q}});
assert.match($('#page-content').innerHTML,/Учёба под контролем/);
click({},'',true);assert.equal($('#task-dialog').open,true);
$('#task-title').value='Проверить интерфейс';$('#task-subject').value='ml';$('#task-date').value='2026-12-30';$('#task-priority').value='high';$('#task-description').value='Тест <script>не код</script>';
$('#task-form').events.submit({preventDefault(){}});assert.equal($('#task-dialog').open,false);
let last=JSON.parse(store.sroki_tasks_v1).at(-1);assert.equal(last.title,'Проверить интерфейс');assert.equal(last.done,false);
click({view:'tasks',status:'active'});search('проверить интерфейс');
assert.match($('#filtered-list').innerHTML,/Проверить интерфейс/);
click({edit:last.id});assert.equal($('#task-description').value,'Тест <script>не код</script>');
$('#task-title').value='Проверить итог';$('#task-form').events.submit({preventDefault(){}});
search('проверить итог');assert.match($('#filtered-list').innerHTML,/Проверить итог/);
click({toggle:last.id});assert.equal(JSON.parse(store.sroki_tasks_v1).at(-1).done,true);assert.match($('#filtered-list').innerHTML,/Ничего не найдено/);
click({status:'done'});assert.match($('#filtered-list').innerHTML,/Проверить итог/);
click({toggle:last.id});assert.equal(JSON.parse(store.sroki_tasks_v1).at(-1).done,false);
click({status:'active'});click({edit:last.id});$('#delete-task').onclick();assert.equal($('#confirm-dialog').open,true);
$('#cancel-delete').onclick();assert.equal($('#task-dialog').open,true);$('#delete-task').onclick();$('#confirm-delete').onclick();assert.equal(JSON.parse(store.sroki_tasks_v1).find(t=>t.id===last.id),undefined);
click({page:'calendar'});assert.equal(($('#page-content').innerHTML.match(/class="day-cell /g)||[]).length,42);click({},'next-month');assert.equal(($('#page-content').innerHTML.match(/class="day-cell /g)||[]).length,42);
click({day:'2026-12-30'});click({},'',true);assert.equal($('#task-date').value,'2026-12-30');
console.log('OK: app.js DOM harness (create, edit, toggle, search, delete cancel/confirm, persistence, calendar).');

click({page:'risk'});assert.match($('#page-content').innerHTML,/Прогноз риска дедлайна/);assert.match($('#page-content').innerHTML,/синтетических примерах/);
$('#risk-days').valueAsNumber=1;$('#risk-hours').valueAsNumber=18;$('#risk-parallel').valueAsNumber=6;
$('#risk-form').events.submit({preventDefault(){}});assert.match($('#risk-result').innerHTML,/Высокий риск/);
const high=$('#risk-result').innerHTML;$('#risk-days').valueAsNumber=14;$('#risk-hours').valueAsNumber=1;$('#risk-parallel').valueAsNumber=0;
$('#risk-form').events.submit({preventDefault(){}});assert.match($('#risk-result').innerHTML,/Низкий риск/);assert.notEqual($('#risk-result').innerHTML,high);
$('#risk-hours').valueAsNumber=25;$('#risk-form').events.submit({preventDefault(){}});assert.match($('#risk-error').textContent,/Допустимые значения/);
console.log('OK: ML screen, result changes with numeric scenario, invalid values rejected.');
