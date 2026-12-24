(() => {
  'use strict';
  const C=window.DeadlineCore, R=window.DeadlineRisk;
  const $=sel=>document.querySelector(sel), $$=sel=>[...document.querySelectorAll(sel)];
  const STORAGE='sroki_tasks_v1', today=new Date();
  const icons={
    active:'<svg viewBox="0 0 24 24"><path d="M9 6h12M9 12h12M9 18h12M3 6l1 1 2-2M3 12l1 1 2-2M3 18l1 1 2-2"/></svg>',
    clock:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l4 2"/></svg>',
    check:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/></svg>',
    edit:'<svg viewBox="0 0 24 24"><path d="m4 16 12-12 4 4-12 12H4zm9-9 4 4"/></svg>'
  };
  let warning='', tasks=read();
  let page='overview',subject='all',filter='active',search='',month=new Date(today.getFullYear(),today.getMonth(),1), selectedDate=C.iso(today), lastFocus=null,editingId=null, toastTimer;
  let riskTask='manual',riskDays=2,riskHours=4,riskParallel=3,riskResult=null;
  const labels={active:'В работе',all:'Все',late:'Просрочено',week:'До 7 дней',done:'Готово'};
  const escape=s=>String(s??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const fmt=(d,options)=>new Intl.DateTimeFormat('ru-RU',options).format(typeof d==='string'?C.fromISO(d):d);
  const capitalize = s=>s.charAt(0).toUpperCase()+s.slice(1);
  const course=id=>C.subjects.find(s=>s.id===id)||C.subjects[3];
  function read(){
    try{
      const raw=localStorage.getItem(STORAGE);
      if(raw===null)return C.seed(today);
      const parsed=JSON.parse(raw);
      if(!Array.isArray(parsed)||!parsed.every(t=>typeof t.id==='string'&&typeof t.done==='boolean'&&!C.validate(t)))throw Error('Некорректные данные');
      return parsed;
    }catch(e){warning='Локальное хранилище недоступно или повреждено. Временно показаны демонстрационные данные.';return C.seed(today)}
  }
  function persist(){try{localStorage.setItem(STORAGE,JSON.stringify(tasks));warning='';}catch(e){warning='Браузер не сохранил изменения. Они останутся доступны до закрытия страницы.';}}
  function statusText(t){const status=C.due(t,today);const n=C.daysUntil(t.date,today);if(status==='done')return 'Готово';if(n===0)return 'Сегодня';if(n===-1)return 'Вчера';if(n===1)return 'Завтра';if(n<0)return fmt(t.date,{day:'numeric',month:'short'});return fmt(t.date,{day:'numeric',month:'short'});}
  function courseTag(t){const s=course(t.subject);return '<span class="course-tag '+s.className+'">'+escape(s.name)+'</span>';}
  function row(t){return '<article class="task-row '+(t.done?'is-done':'')+'"><button class="task-check" data-toggle="'+escape(t.id)+'" aria-label="'+(t.done?'Вернуть в работу: ':'Отметить готовой: ')+escape(t.title)+'" aria-pressed="'+t.done+'">'+(t.done?'✓':'')+'</button><div class="task-info"><button class="task-title task-open" data-edit="'+escape(t.id)+'">'+escape(t.title)+'</button><div class="task-meta">'+courseTag(t)+(t.priority==='high'?'<span class="tag high">Высокий</span>':'')+'</div></div><span class="task-date '+C.due(t,today)+'" title="'+escape(t.date)+'">'+escape(statusText(t))+'</span><button class="icon-btn" data-edit="'+escape(t.id)+'" aria-label="Изменить: '+escape(t.title)+'">'+icons.edit+'</button></article>';}
  function empty(h,p){return '<div class="empty"><div class="empty-symbol" aria-hidden="true">✓</div><h3>'+escape(h)+'</h3><p>'+escape(p)+'</p><button class="secondary" data-add>Создать задачу</button></div>';}
  function overview(){
    const s=C.stats(tasks,today),active=C.filterTasks(tasks,{status:'active'},today);
    const dates=Array.from({length:7},(_,i)=>C.shift(today,i));
    const next=active.filter(t=>C.daysUntil(t.date,today)>=0).slice(0,3);
    const metrics=[['active','active',s.active,'В работе',''],['late','clock',s.late,'Просрочено','warning'],['done','check',s.done,'Готово','success']];
    return `<section class="page-intro"><h1>Учёба под контролем</h1><p class="muted">Один план вместо разрозненных списков. Сфокусируйтесь на ближайших шагах.</p></section>
    <section class="hero" aria-label="Прогресс по задачам"><div><div class="hero-label">ВАШ ПРОГРЕСС</div><h2>${s.active?(s.late?'Начните с просроченной задачи':'Вы на правильном пути'):'Отлично, активных задач нет!'}</h2><p>Выполнено задач: ${s.done} из ${s.total}. Один маленький шаг сегодня упрощает завтра.</p><button class="hero-link" data-view="tasks" data-status="${s.late?'late':'active'}">Перейти к задачам <span aria-hidden="true">→</span></button></div><div class="progress-ring" style="--progress:${s.progress}%" aria-label="Выполнено ${s.progress}%"><div class="ring-text"><strong>${s.progress}%</strong><small>выполнено</small></div></div></section>
    <section class="metrics" aria-label="Статистика">${metrics.map(([id,icon,n,label,kind])=>`<button data-view="tasks" data-status="${id}" class="metric"><span class="metric-icon ${kind}" aria-hidden="true">${icons[icon]}</span><div><strong>${n}</strong><small>${label}</small></div></button>`).join('')}</section>
    <div class="dashboard-grid"><section class="panel"><div class="section-head"><div><h2>Приоритетные задачи</h2><p class="muted">От ближайшего срока к дальнему</p></div><button class="text-button" data-view="tasks" data-status="active">Все задачи →</button></div><div class="task-list">${active.length?active.slice(0,5).map(row).join(''):empty('Всё под контролем','Добавьте следующую учебную задачу.')}</div></section>
    <section class="panel week-card"><div class="section-head"><div><h2>Ближайшая неделя</h2><p class="muted">${escape(fmt(dates[0],{day:'numeric',month:'short'}))} – ${escape(fmt(dates[6],{day:'numeric',month:'short'}))}</p></div><button class="text-button" data-view="calendar">Календарь →</button></div>
    <div class="week-strip">${dates.map((d,i)=>`<button class="week-day ${i===0?'active ':''}${active.some(t=>t.date===C.iso(d))?'has-task':''}" data-day="${C.iso(d)}" aria-label="${escape(fmt(d,{day:'numeric',month:'long',weekday:'long'}))}"><span>${escape(fmt(d,{weekday:'short'}))}</span><strong>${d.getDate()}</strong></button>`).join('')}</div>
    <div class="next-heading"><h3>Скоро</h3><span>${s.week} за 7 дней</span></div><div class="next-list">${next.length?next.map(t=>`<button class="next-entry" data-edit="${escape(t.id)}"><span class="next-date"><b>${C.fromISO(t.date).getDate()}</b><small>${escape(fmt(t.date,{month:'short'}))}</small></span><span><strong>${escape(t.title)}</strong><small>${escape(course(t.subject).name)}</small></span></button>`).join(''):'<p class="muted">Нет предстоящих задач.</p>'}</div><div class="note-card"><strong>ML-прогноз риска</strong>Оцените условный риск не успеть к сроку по времени и нагрузке. <button class="text-button" data-view="risk">Открыть прогноз →</button></div></section></div>`;
  }
  function tasksPage(){
    const subjectName=subject==='all'?'Все задачи':course(subject).name;
    return `<section class="page-intro"><h1>${escape(subjectName)}</h1><p class="muted">Поиск, статусы и предметы помогут быстро найти нужное.</p></section><div class="filters"><label class="searchbox"><span aria-hidden="true">⌕</span><input type="search" id="search-input" aria-label="Поиск задач" placeholder="Поиск задач…" value="${escape(search)}"></label><label><select id="subject-filter" class="filter-select" aria-label="Предмет"><option value="all">Все предметы</option>${C.subjects.map(s=>`<option value="${s.id}" ${subject===s.id?'selected':''}>${escape(s.name)}</option>`).join('')}</select></label></div>
    <section class="panel"><div class="tabs" role="group" aria-label="Статус">${Object.entries(labels).map(([id,label])=>`<button class="tab-button ${id===filter?'is-current':''}" data-status="${id}" aria-pressed="${id===filter}">${label}</button>`).join('')}</div><div class="section-head"><h2>Задачи</h2><p class="muted" id="results-count"></p></div><div class="task-list" id="filtered-list"></div></section>`;
  }
  function filtered(){
    const list=C.filterTasks(tasks,{status:filter,subject,search},today);
    $('#filtered-list').innerHTML=list.length?list.map(row).join(''):empty('Ничего не найдено','Попробуйте изменить фильтр или создать задачу.');
    $('#results-count').textContent='Найдено: '+list.length;
  }
  function calendar(){
    const monday=(month.getDay()+6)%7,start=C.shift(month,-monday);
    const cells=Array.from({length:42},(_,i)=>C.shift(start,i));
    const list=C.filterTasks(tasks,{date:selectedDate,status:'all'},today);
    return `<section class="page-intro"><h1>Календарь</h1><p class="muted">Посмотрите сроки на месяц и выберите день, чтобы увидеть его задачи.</p></section><div class="calendar-layout"><section class="panel"><div class="section-head"><h2>${escape(capitalize(fmt(month,{month:'long',year:'numeric'})))}</h2><div class="calendar-controls"><button class="icon-btn" id="prev-month" aria-label="Предыдущий месяц">‹</button><button class="secondary" id="this-month">Сегодня</button><button class="icon-btn" id="next-month" aria-label="Следующий месяц">›</button></div></div><div class="month-grid">${['Пн','Вт','Ср','Чт','Пт','Сб','Вс'].map(s=>`<div class="day-name">${s}</div>`).join('')}${cells.map(d=>{const key=C.iso(d),forDay=tasks.filter(t=>t.date===key);return `<button class="day-cell ${d.getMonth()!==month.getMonth()?'outside ':''}${key===C.iso(today)?'today ':''}${key===selectedDate?'selected':''}" data-day="${key}" aria-pressed="${key===selectedDate}" aria-label="${escape(fmt(d,{day:'numeric',month:'long'}))}, задач: ${forDay.length}"><strong>${d.getDate()}</strong>${forDay.slice(0,2).map(t=>`<small class="${t.done?'done':''}">${escape(t.title)}</small>`).join('')}${forDay.length>2?'<small>+'+(forDay.length-2)+' ещё</small>':''}</button>`;}).join('')}</div></section><section class="panel"><div class="section-head"><div><h2>${escape(fmt(selectedDate,{day:'numeric',month:'long'}))}</h2><p class="muted">Задач: ${list.length}</p></div><button class="icon-btn" data-add aria-label="Добавить задачу на дату">＋</button></div><div class="task-list">${list.length?list.map(row).join(''):empty('Свободный день','Можно добавить задачу на эту дату.')}</div></section></div>`;
  }
  function riskPage(){
    const available=tasks.filter(t=>!t.done&&C.daysUntil(t.date,today)>=0&&C.daysUntil(t.date,today)<=14);
    return `<section class="page-intro"><span class="risk-kicker">МАШИННОЕ ОБУЧЕНИЕ · ДЕМО</span><h1>Прогноз риска дедлайна</h1><p class="muted">Оцените нагрузку и проверьте, как изменение плана влияет на прогноз.</p></section>
    <div class="risk-layout"><section class="panel"><div class="section-head"><div><h2>Параметры задачи</h2><p class="muted">Выберите задачу или задайте экспериментальный сценарий.</p></div></div>
      <form id="risk-form" class="risk-form"><label for="risk-task">Задача</label><select id="risk-task"><option value="manual">Свой сценарий</option>${available.map(t=>`<option value="${escape(t.id)}" ${riskTask===t.id?'selected':''}>${escape(t.title)}</option>`).join('')}</select>
      <div class="risk-fields"><div><label for="risk-days">Дней до срока</label><input id="risk-days" type="number" min="0" max="14" step="1" required value="${riskDays}"></div><div><label for="risk-hours">Осталось часов работы</label><input id="risk-hours" type="number" min="1" max="24" step="1" required value="${riskHours}"></div><div><label for="risk-parallel">Других открытых задач</label><input id="risk-parallel" type="number" min="0" max="12" step="1" required value="${riskParallel}"></div></div>
      <p class="muted risk-hint">Горизонт модели — 14 дней. Длительность оцените сами. Число задач при выборе подставляется автоматически, его можно изменить.</p><div id="risk-error" role="alert" class="form-error"></div><button class="primary" type="submit">Рассчитать риск</button></form></section>
      <section class="panel risk-panel"><h2>Результат модели</h2><div id="risk-result" role="status" aria-live="polite">${riskResult===null?'<div class="risk-placeholder"><span aria-hidden="true">⌁</span><h3>Готово к расчёту</h3><p class="muted">Укажите параметры слева, чтобы получить оценку.</p></div>':resultMarkup(riskResult)}</div>
      <p class="risk-disclaimer">Демонстрационная логистическая регрессия, обученная на синтетических примерах. Не валидирована на реальных студентах; результат не гарантирует сдачу или просрочку.</p></section></div>
    <section class="note-card risk-explanation"><strong>Как это работает</strong> Модель оценивает условную вероятность опоздания по трём числовым признакам. Данные не покидают браузер. Сравните два сценария: увеличьте доступное время или уменьшите нагрузку.</section>`;
  }
  function resultMarkup(p){
    const percent=Math.round(p*100), level=R.level(p);
    return `<div class="risk-output"><span class="risk-badge risk-${level.id}">${level.label} риск</span><strong class="risk-value">${percent}%</strong><span class="muted">Условная вероятность просрочки</span><div class="risk-meter" role="progressbar" aria-label="Демонстрационный риск" aria-valuenow="${percent}" aria-valuemin="0" aria-valuemax="100"><span class="risk-fill risk-${level.id}" style="width:${percent}%"></span></div><p>${level.tip}</p></div>`;
  }
  function sidebar(){
    $('#nav-count').textContent=tasks.filter(t=>!t.done).length;
    $('#subject-nav').innerHTML=C.subjects.map(s=>`<button class="subject-button ${page==='tasks'&&subject===s.id?'is-current':''}" data-subject="${s.id}" ${page==='tasks'&&subject===s.id?'aria-current="page"':''}><span class="course-dot ${s.className}"></span><span>${escape(s.name)}</span><span class="subject-count">${tasks.filter(t=>!t.done&&t.subject===s.id).length}</span></button>`).join('');
    $$('.nav-button').forEach(b=>{const cur=b.dataset.page===page&&!(page==='tasks'&&subject!=='all');b.classList.toggle('is-current',cur);if(cur)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
  }
  function render(focusSelector){
    sidebar();
    $('#today-label').textContent=capitalize(fmt(today,{weekday:'long',day:'numeric',month:'long'}));
    $('#page-content').innerHTML=(warning?'<div class="storage-warning" role="alert">'+escape(warning)+'</div>':'')+(page==='overview'?overview():page==='tasks'?tasksPage():page==='risk'?riskPage():calendar());
    if(page==='tasks')filtered();
    if(page==='risk'){
      $('#risk-form').addEventListener('submit',e=>{e.preventDefault();
        try{
          riskDays=$('#risk-days').valueAsNumber;riskHours=$('#risk-hours').valueAsNumber;riskParallel=$('#risk-parallel').valueAsNumber;
          riskResult=R.predict(riskDays,riskHours,riskParallel);$('#risk-error').textContent='';$('#risk-result').innerHTML=resultMarkup(riskResult);
        }catch(e){riskResult=null;$('#risk-error').textContent=e.message;$('#risk-result').textContent='Проверьте значения и повторите расчёт.';}
      });
    }
    if(focusSelector){const el=$(focusSelector);if(el)el.focus();}
  }
  function toast(s){clearTimeout(toastTimer);const el=$('#toast');el.textContent=s;el.hidden=false;toastTimer=setTimeout(()=>el.hidden=true,4000);}
  function navigate(next,{status='active',sub='all',date}={}){
    page=next;filter=status;subject=sub;search='';
    if(date){selectedDate=date;const d=C.fromISO(date);month=new Date(d.getFullYear(),d.getMonth(),1);}
    render();$('#page-content').focus();window.scrollTo({top:0,behavior:'auto'});
  }
  const dialog=$('#task-dialog'),form=$('#task-form');
  function openTask(id){
    lastFocus=document.activeElement;const t=tasks.find(t=>t.id===id);editingId=t?.id||null;
    $('#dialog-title').textContent=t?'Изменить задачу':'Новая задача';$('#task-id').value=editingId||'';
    $('#task-title').value=t?.title||'';$('#task-subject').innerHTML=C.subjects.map(s=>'<option value="'+s.id+'">'+escape(s.name)+'</option>').join('');
    $('#task-subject').value=t?.subject||(subject!=='all'?subject:'analysis');$('#task-date').value=t?.date||(page==='calendar'?selectedDate:C.iso(today));$('#task-priority').value=t?.priority||'normal';$('#task-description').value=t?.description||'';$('#task-error').textContent='';$('#delete-task').hidden=!t;dialog.showModal();$('#task-title').focus();
  }
  function closeTask(){dialog.close();if(lastFocus?.isConnected)lastFocus.focus();}
  function changeTask(t,msg){tasks=tasks.map(x=>x.id===t.id?t:x);persist();render();if(msg)toast(msg);}
  form.addEventListener('submit',e=>{e.preventDefault();
    const old=tasks.find(t=>t.id===editingId);
    const task={id:old?.id||(window.crypto?.randomUUID?.()||Date.now()+'-'+Math.random().toString(16).slice(2)),title:$('#task-title').value.trim(),subject:$('#task-subject').value,date:$('#task-date').value,priority:$('#task-priority').value,description:$('#task-description').value.trim(),done:old?.done||false};
    const err=C.validate(task);if(err){$('#task-error').textContent=err;return;}
    tasks=old?tasks.map(t=>t.id===old.id?task:t):[...tasks,task];persist();closeTask();if(page==='tasks'&&!old){filter='active';subject='all';search='';} render();toast(old?'Изменения сохранены':'Задача добавлена');
  });
  $('#cancel-dialog').onclick=closeTask;$('#close-dialog').onclick=closeTask;
  dialog.addEventListener('cancel',()=>{if(lastFocus?.isConnected)queueMicrotask(()=>lastFocus.focus());});
  $('#delete-task').onclick=()=>$('#confirm-dialog').showModal();
  $('#cancel-delete').onclick=()=>$('#confirm-dialog').close();
  $('#confirm-delete').onclick=()=>{tasks=tasks.filter(t=>t.id!==editingId);persist();$('#confirm-dialog').close();closeTask();render();toast('Задача удалена');};
  document.addEventListener('click',e=>{
    const b=e.target.closest('button,a[data-page]');if(!b)return;
    if(b.matches('[data-add]'))return openTask(null);
    if(b.dataset.edit)return openTask(b.dataset.edit);
    if(b.dataset.toggle){const t=tasks.find(t=>t.id===b.dataset.toggle);return t&&changeTask({...t,done:!t.done},t.done?'Задача снова в работе':'Задача выполнена!');}
    if(b.dataset.page){e.preventDefault();return navigate(b.dataset.page);}
    if(b.dataset.view)return navigate(b.dataset.view,{status:b.dataset.status||'active'});
    if(b.dataset.subject)return navigate('tasks',{sub:b.dataset.subject});
    if(b.dataset.status){filter=b.dataset.status;return render();}
    if(b.dataset.day){const d=C.fromISO(b.dataset.day);if(page!=='calendar')return navigate('calendar',{date:b.dataset.day});selectedDate=b.dataset.day;month=new Date(d.getFullYear(),d.getMonth(),1);return render();}
    if(b.id==='prev-month'||b.id==='next-month'){month=new Date(month.getFullYear(),month.getMonth()+(b.id==='next-month'?1:-1),1);selectedDate=C.iso(month);return render();}
    if(b.id==='this-month'){month=new Date(today.getFullYear(),today.getMonth(),1);selectedDate=C.iso(today);return render();}
  });
  document.addEventListener('input',e=>{if(e.target.id==='search-input'){search=e.target.value;filtered();}
    if(page==='risk'&&['risk-days','risk-hours','risk-parallel'].includes(e.target.id)){
      riskResult=null;$('#risk-result').innerHTML='<div class="risk-placeholder"><h3>Параметры изменены</h3><p class="muted">Рассчитайте заново.</p></div>';
    }});
  document.addEventListener('change',e=>{
    if(e.target.id==='subject-filter'){subject=e.target.value;render();}
    if(page==='risk'&&e.target.id==='risk-task'){
      riskTask=e.target.value;riskResult=null;
      const task=tasks.find(t=>t.id===riskTask);
      if(task){riskDays=Math.max(0,Math.min(14,C.daysUntil(task.date,today)));riskParallel=Math.min(12,tasks.filter(t=>!t.done&&t.id!==task.id).length);}
      riskHours=Number($('#risk-hours').value)||4;render();
    }
  });
  render();
})();
