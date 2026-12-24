(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DeadlineCore = api;
})(typeof window !== 'undefined' ? window : globalThis, function () {
  'use strict';
  const subjects = [
    {id:'analysis',name:'Анализ данных',className:'analysis'},
    {id:'interfaces',name:'Интерфейсы',className:'interfaces'},
    {id:'ml',name:'Машинное обучение',className:'ml'},
    {id:'other',name:'Другие предметы',className:'other'}
  ];
  const pad = n => String(n).padStart(2,'0');
  const iso = d => d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
  const fromISO = s => {const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d,12);};
  const shift = (date,days) => {const d = new Date(date);d.setDate(d.getDate()+days);return d;};
  const validDate = s => typeof s === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(s) && !isNaN(fromISO(s)) && iso(fromISO(s))===s;
  const daysUntil = (target, today) => {const [a,b,c] = target.split('-').map(Number), [x,y,z]=iso(today).split('-').map(Number);return Math.round((Date.UTC(a,b-1,c)-Date.UTC(x,y-1,z))/86400000);};
  const due = (task,today) => {const n = daysUntil(task.date,today);if(task.done)return 'done';if(n<0)return 'late';if(n===0)return 'today';if(n<=7)return 'week';return 'later';};
  function sortTasks(tasks,today) {return [...tasks].sort((a,b)=>Number(a.done)-Number(b.done)||(a.date.localeCompare(b.date))||Number(b.priority==='high')-Number(a.priority==='high')||a.title.localeCompare(b.title,'ru'));}
  function filterTasks(tasks, filters, today) {
    const q=(filters.search||'').trim().toLocaleLowerCase('ru');
    return sortTasks(tasks.filter(t => {
      if(filters.subject && filters.subject !== 'all' && t.subject!==filters.subject) return false;
      if(q && !(t.title+' '+t.description+' '+subjects.find(s=>s.id===t.subject)?.name).toLocaleLowerCase('ru').includes(q))return false;
      if(filters.status==='active' && t.done)return false;
      if(filters.status==='done' && !t.done)return false;
      if(filters.status==='late' && due(t,today)!=='late')return false;
      if(filters.status==='week' && !['week','today'].includes(due(t,today)))return false;
      if(filters.date && t.date!==filters.date)return false;
      return true;
    }),today);
  }
  function stats(tasks,today){
    return {total:tasks.length,active:tasks.filter(t=>!t.done).length,done:tasks.filter(t=>t.done).length,late:tasks.filter(t=>due(t,today)==='late').length,week:tasks.filter(t=>['today','week'].includes(due(t,today))).length,progress:tasks.length?Math.round(tasks.filter(t=>t.done).length/tasks.length*100):0};
  }
  function validate(input) {
    const title=String(input.title||'').trim();
    if(title.length<1||title.length>100)return 'Введите название от 1 до 100 символов.';
    if(!subjects.some(s=>s.id===input.subject))return 'Выберите предмет.';
    if(!validDate(input.date))return 'Укажите корректную дату.';
    if(!['normal','high'].includes(input.priority))return 'Выберите приоритет.';
    if(String(input.description||'').length>500)return 'Заметка должна быть не длиннее 500 символов.';
    return '';
  }
  function seed(today){
    const d=n=>iso(shift(today,n));
    return [
      {id:'demo-1',title:'Проверить и описать датасет',subject:'analysis',date:d(-1),priority:'high',description:'Уточнить значения столбцов и долю пропусков.',done:false},
      {id:'demo-2',title:'Собрать структуру презентации',subject:'interfaces',date:d(0),priority:'high',description:'Бриф, конкуренты, сценарий и дизайн-система.',done:false},
      {id:'demo-3',title:'Проверить метрики модели',subject:'ml',date:d(2),priority:'normal',description:'Подготовить сравнение с базовой моделью.',done:false},
      {id:'demo-4',title:'Сверить SQL и pandas',subject:'analysis',date:d(4),priority:'normal',description:'Сравнить результаты группировки.',done:false},
      {id:'demo-5',title:'Подготовить демонстрацию интерфейса',subject:'interfaces',date:d(6),priority:'normal',description:'Проверить основные сценарии на телефоне.',done:false},
      {id:'demo-6',title:'Собрать черновые требования',subject:'other',date:d(-2),priority:'normal',description:'Выписать список материалов.',done:true}
    ];
  }
  return {subjects,iso,fromISO,shift,validDate,daysUntil,due,sortTasks,filterTasks,stats,validate,seed};
});
