from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
ROOT=Path(__file__).resolve().parents[1]
M=ROOT/'design/practice-3/mockups'
F='/usr/share/fonts/truetype/artifacts/inter/Inter_400Regular.ttf'
B='/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf'
W,H=1600,900
BG='#F5F7FC';WHITE='#FFFFFF';INK='#17223B';MUT='#596984';BORDER='#E2E8F1';BLUE='#3258D6';BD='#2243B5';PALE='#EFF3FF';RED='#B02C3A';RBG='#FDECEF';ORANGE='#9B5C12';OBG='#FFF2D6';GREEN='#17734C';GBG='#E8F6EE';PURPLE='#9951A0';TEAL='#147D73'
pr=Presentation();pr.slide_width=Inches(W/120);pr.slide_height=Inches(H/120)
images=[]
def rgb(c):return RGBColor.from_string(c.lstrip('#'))
def font(n,b=False):return ImageFont.truetype(B if b else F,n)
def num(n):return Inches(n/120)
def split(d,s,f,w):
  out=[]
  for para in s.split('\n'):
    if not para:out.append('');continue
    row=''
    for word in para.split():
      can=(row+' '+word).strip()
      if row and d.textlength(can,font=f)>w:
        out.append(row);row=word
      else:row=can
    out.append(row)
  return out
class Slide:
  def __init__(self,n,section,title=None,sub=None,dark=False):
    self.slide=pr.slides.add_slide(pr.slide_layouts[6])
    self.im=Image.new('RGB',(W,H),INK if dark else BG);self.d=ImageDraw.Draw(self.im)
    bg=self.slide.background.fill;bg.solid();bg.fore_color.rgb=rgb(INK if dark else BG)
    self.n=n;self.dark=dark
    self.text(72,42,'СРОКИ.  /  '+section.upper(),17,WHITE if dark else BLUE,b=True,w=1300)
    self.text(1455,42,f'{n:02}/10',17,'#C9D5EA' if dark else MUT,b=True,w=95)
    if title:self.text(72,94,title,46,WHITE if dark else INK,b=True,w=1450)
    if sub:self.text(74,161,sub,23,'#C9D5EA' if dark else MUT,w=1440)
    self.rect(72,840,1456,1,0,'#415476' if dark else BORDER)
    self.text(72,856,'Разработка интерфейсов   •   учебный проект',15,'#C9D5EA' if dark else MUT,w=1150)
  def rect(self,x,y,w,h,r=0,color=WHITE,border=None):
    if r:self.d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=color,outline=border,width=2 if border else 1)
    else:self.d.rectangle((x,y,x+w,y+h),fill=color,outline=border)
    sh=self.slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE if r else MSO_AUTO_SHAPE_TYPE.RECTANGLE,num(x),num(y),num(w),num(h))
    sh.fill.solid();sh.fill.fore_color.rgb=rgb(color)
    if border:sh.line.color.rgb=rgb(border);sh.line.width=Pt(1)
    else:sh.line.fill.background()
    if r:
      try:sh.adjustments[0]=min(.45,r/min(w,h))
      except:pass
    return sh
  def text(self,x,y,s,n=24,color=INK,b=False,w=1450,lead=None):
    f=font(n,b);lead=lead or int(n*1.22)
    lines=split(self.d,s,f,w)
    for i,ln in enumerate(lines):
      if not ln:continue
      yy=y+i*lead
      self.d.text((x,yy),ln,font=f,fill=color,anchor='lt')
      tb=self.slide.shapes.add_textbox(num(x),num(yy-2),num(w+5),num(lead+6))
      tf=tb.text_frame;tf.clear();tf.word_wrap=False
      tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
      p=tf.paragraphs[0];p.space_before=Pt(0);p.space_after=Pt(0)
      r=p.add_run();r.text=ln;r.font.name='Arial';r.font.size=Pt(n*.60);r.font.bold=b;r.font.color.rgb=rgb(color)
    return y+len(lines)*lead
  def image(self,path,x,y,maxw,maxh,frame=False):
    im=Image.open(path).convert('RGB');im.thumbnail((maxw,maxh),Image.Resampling.LANCZOS);ww,hh=im.size
    if frame:self.rect(x-5,y-5,ww+10,hh+10,14,WHITE,BORDER)
    self.im.paste(im,(x,y));self.slide.shapes.add_picture(str(path),num(x),num(y),width=num(ww),height=num(hh));return ww,hh
  def card(self,x,y,w,h,number,title,body,color=BLUE):
    self.rect(x,y,w,h,22,WHITE,BORDER)
    self.rect(x+20,y+22,54,48,13,PALE)
    self.text(x+31,y+34,number,21,color,b=True,w=46)
    self.text(x+22,y+88,title,29,INK,b=True,w=w-44)
    self.text(x+22,y+141,body,22,MUT,w=w-44,lead=30)
  def foot(self,s):self.text(74,806,s,14,MUT,w=1450)
  def end(self):images.append(self.im)
# 1
s=Slide(1,'Продукт',dark=True)
s.rect(72,122,110,110,27,BLUE)
s.text(96,144,'✓',62,WHITE,b=True,w=85)
s.text(72,264,'Сроки.',91,WHITE,b=True,w=685)
s.text(76,381,'Учебный планировщик',39,'#DCE6FF',b=True,w=720)
s.text(78,454,'Объединяет задачи по предметам и помогает видеть ближайшие дедлайны.',27,'#C9D5EA',w=635,lead=37)
s.rect(76,630,470,58,15,BLUE);s.text(97,647,'Локальный MVP  •  Русский интерфейс',19,WHITE,b=True,w=435)
s.text(78,746,'ФИО: ______________________',19,'#C9D5EA',w=600)
s.image(M/'overview-desktop.png',765,176,765,550,True)
s.text(771,699,'Визуальный концепт',16,'#C9D5EA',w=650)
s.end()
# 2
s=Slide(2,'Бриф','Проблема и целевая аудитория','Один вопрос: что нужно сделать следующим и до какого срока?')
s.card(72,233,460,450,'01','Проблема','Задания находятся в разных местах. Легко потерять срок или забыть, какую работу уже сделали.')
s.card(570,233,460,450,'02','Для кого','Студенты с несколькими дисциплинами и пересдачами. Сценарная персона: студент, который вечером планирует ближайшие дни.')
s.card(1068,233,460,450,'03','Цель MVP','Записать дедлайн, найти задачу, обновить статус, проверить срок в календаре — без регистрации и Интернета.')
s.rect(72,714,1456,73,16,PALE);s.text(94,735,'JTBD: когда узнаю срок сдачи, хочу занести его в один список и видеть следующее действие.',25,BD,b=True,w=1400)
s.end()
# 3
s=Slide(3,'Конкуренты','Что взято из существующих решений','Официальные материалы, без копирования интерфейсов.')
for x,name,source,pattern,adapt,c in [
 (72,'Todoist','todoist.com/features','Приоритеты, Today/Upcoming, фильтры.','Личная панель ближайших дел.',BLUE),
 (570,'TickTick','ticktick.com/features','Календарь и умные списки.','Выбор дня и сроки по предметам.',TEAL),
 (1068,'Trello','trello.com/guide/trello-101','Карточки и прозрачные этапы работы.','Компактная задача + статус.',PURPLE)]:
    s.rect(x,233,460,491,20,WHITE,BORDER)
    s.rect(x+22,257,416,64,13,PALE);s.text(x+42,273,name,34,c,b=True,w=390)
    s.text(x+23,347,'Паттерн',18,BLUE,b=True,w=400);s.text(x+23,383,pattern,25,INK,w=411,lead=32)
    s.text(x+23,482,'Адаптация',18,BLUE,b=True,w=400);s.text(x+23,519,adapt,25,INK,w=411,lead=32)
    s.text(x+23,675,source,15,MUT,w=410)
s.text(74,758,'Отличие «Сроков»: предмет и календарная дата на первом месте; нет командных досок, привычек и лишних настроек.',22,BD,b=True,w=1450)
s.end()
# 4
s=Slide(4,'User flow','Путь от намерения до результата','Валидация, возврат и отмена — часть сценария.')
s.image(M/'user-flow.png',82,224,1435,575,False)
s.foot('Источник: схема проекта. Подробные состояния в design/practice-3/README.md.')
s.end()
# 5
s=Slide(5,'Визуальный концепт','Один интерфейс для ноутбука и телефона','Чистая сетка, заметный прогресс, сроки видны в каждой карточке.')
s.image(M/'overview-desktop.png',76,227,930,560,True)
s.image(M/'overview-mobile.png',1040,220,210,565,True)
s.text(1280,245,'Навигация',23,INK,b=True,w=250);s.text(1280,287,'Обзор, список и календарь.',20,MUT,w=235,lead=28)
s.text(1280,377,'Адаптация',23,INK,b=True,w=250);s.text(1280,419,'Боковая панель становится верхней.',20,MUT,w=235,lead=28)
s.text(1280,560,'Сигналы',23,INK,b=True,w=250);s.text(1280,602,'Подпись срока и цвет состояния.',20,MUT,w=235,lead=28)
s.foot('Проектные дизайн-макеты, не скриншоты браузера; исходные PNG в design/practice-3/mockups.')
s.end()
# 6
s=Slide(6,'Дизайн-система','Компоненты и токены','Стили заданы в :root файла styles.css; один источник значений.')
for i,(lbl,c,txtc) in enumerate([('Акцент',BLUE,WHITE),('Текст',INK,WHITE),('Фон',BG,INK),('Успех',GREEN,WHITE),('Ошибка',RED,WHITE),('Внимание',ORANGE,WHITE)]):
    x=72+i*243
    s.rect(x,225,225,128,16,c,BORDER)
    s.text(x+16,243,lbl,21,txtc,b=True,w=195)
    s.text(x+16,302,c.upper(),19,txtc,w=190)
s.rect(72,395,708,367,20,WHITE,BORDER);s.text(98,423,'Типографика и отступы',28,INK,b=True,w=650)
s.text(98,480,'H1 • 35 px / 800',37,INK,b=True,w=640);s.text(98,547,'H2 • 20–25 px / 800',25,INK,b=True,w=640);s.text(98,597,'Текст • 13–14 px',21,MUT,w=640);s.text(98,644,'4 / 8 / 12 / 16 / 24 / 32 / 40 px',23,BLUE,b=True,w=650)
s.rect(808,395,720,367,20,WHITE,BORDER);s.text(834,423,'Кнопки и состояния',28,INK,b=True,w=650)
s.rect(834,484,215,61,12,BLUE);s.text(858,503,'+ Новая задача',20,WHITE,b=True,w=188)
s.rect(1066,484,176,61,12,WHITE,BORDER);s.text(1101,503,'Отмена',20,INK,b=True,w=124)
s.rect(834,565,640,73,12,WHITE,BORDER);s.rect(850,584,33,33,10,WHITE,'#99A8C0');s.text(899,581,'Подготовить защиту',22,INK,b=True,w=403);s.text(899,613,'Интерфейсы · Высокий',16,MUT,w=421);s.text(1316,596,'Сегодня',17,ORANGE,b=True,w=155)
s.text(834,668,'Подпись + иконка: состояние не только цветом.',20,MUT,w=630)
s.end()
# 7
s=Slide(7,'Handoff','От дизайн-системы к коду','HTML5 + CSS + JavaScript; модель обучается отдельно в Python.')
arr=[('index.html','Разметка, формы, навигация'),('styles.css','Токены, компоненты, сетка'),('model.js','Даты, валидация, фильтры'),('app.js, risk.js','Отображение, данные и инференс')]
for i,(f,desc) in enumerate(arr):
  y=232+i*122;s.rect(72,y,700,105,16,WHITE,BORDER);s.text(96,y+19,f,24,BLUE,b=True,w=650);s.text(96,y+55,desc,20,MUT,w=650)
s.rect(802,232,726,471,22,INK)
s.text(827,259,'ПРЕДЛОЖЕНИЕ ДЛЯ BACKEND',19,'#AEBFE7',b=True,w=676)
s.text(827,305,'POST /api/v1/tasks',28,WHITE,b=True,w=650)
s.text(827,365,'title, subject, date, priority',24,'#DCE6FF',w=650)
s.text(827,415,'201  •  созданная задача с id',22,'#BCE7CF',w=650)
s.text(827,462,'400  •  ошибка валидации',22,'#FFD0D5',w=650)
s.text(827,524,'Это описанный контракт, а не реализованный API. Сейчас данные хранит браузер.',23,'#DCE6FF',w=652,lead=31)
s.foot('Карты компонентов и структура данных: handoff/README.md.')
s.end()
# 8
s=Slide(8,'Демонстрация','Рабочий сценарий: создать и закрыть задачу','Откройте handoff/index.html или localhost:8000 после запуска.')
s.image(M/'task-form.png',74,225,890,570,True)
for i,(n,t,body) in enumerate([('1','Записать','Название, предмет и срок.'),('2','Найти','Поиск и фильтр по предмету.'),('3','Завершить','Отметка → «Готово»; прогресс меняется.'),('4','Проверить','Календарь, перезагрузка и сохранение.')]):
    y=238+i*131;s.rect(985,y,543,111,17,WHITE,BORDER);s.rect(1004,y+20,48,48,12,PALE);s.text(1020,y+32,n,22,BLUE,b=True,w=36);s.text(1066,y+16,t,24,INK,b=True,w=442);s.text(1066,y+54,body,20,MUT,w=430,lead=25)
s.foot('Макет формы. Покажите реальные действия в браузере, а не только презентацию.')
s.end()
# 9: ML demonstration
s=Slide(9,'ML-прогноз','Оценка риска дедлайна','Локальный деморежим: логистическая регрессия на синтетических примерах.')
s.rect(72,235,700,460,20,WHITE,BORDER)
s.text(100,260,'Входные признаки',29,INK,b=True,w=640)
for i,(title,val) in enumerate([('Дней до срока','0'),('Часов работы','24'),('Других задач','12')]):
  y=330+i*82;s.text(100,y,title,22,MUT,w=490);s.rect(548,y-8,192,50,12,PALE);s.text(571,y+2,val,24,BLUE,b=True,w=160)
s.rect(100,593,300,62,12,BLUE);s.text(120,610,'Рассчитать риск',23,WHITE,b=True,w=270)
s.rect(804,235,724,460,20,WHITE,BORDER)
s.text(832,260,'Результат модели',29,INK,b=True,w=655)
s.rect(832,324,240,45,11,RBG);s.text(852,333,'Высокий риск',22,RED,b=True,w=217)
s.text(832,386,'99%',75,INK,b=True,w=330);s.text(832,476,'Условная вероятность просрочки',24,MUT,w=660)
s.rect(832,533,655,15,7,PALE);s.rect(832,533,648,15,7,RED);s.text(832,578,'Разбейте задачу на этапы и забронируйте время для первого шага.',23,INK,w=655,lead=29)
s.rect(72,735,1456,57,14,PALE);s.text(99,751,'ROC-AUC 0,844 на 450 синтетических примерах. Реальный прогноз не валидирован.',22,BD,b=True,w=1390)
s.end()
# 10
s=Slide(10,'Итог','Что готово и что улучшить','MVP показывает ключевую ценность — управление учебными дедлайнами.')
s.rect(72,231,710,475,22,WHITE,BORDER);s.text(98,255,'Реализовано',29,INK,b=True,w=650)
for i,t in enumerate(['Обзор и вычисляемый прогресс','Создание, редактирование, поиск, статусы','Календарь и локальное сохранение','ML-экран и модульные тесты']):
    y=317+i*83;s.rect(99,y,35,35,10,GBG);s.text(105,y+4,'✓',23,GREEN,b=True,w=35);s.text(154,y+3,t,23,INK,w=603)
s.rect(810,231,718,475,22,WHITE,BORDER);s.text(836,255,'Следующая итерация',29,INK,b=True,w=650)
for i,t in enumerate(['Повторить браузерный E2E (бинарник отсутствовал)','Проверить доступность с реальными пользователями','Добавить авторизацию и синхронизацию','Напоминания и резервное копирование']):
    y=317+i*83;s.rect(836,y,35,35,10,PALE);s.text(848,y+4,'→',22,BLUE,b=True,w=35);s.text(887,y+3,t,23,INK,w=600,lead=28)
s.rect(72,736,1456,56,14,PALE);s.text(98,751,'ML: синтетическое демо. Нет сервера, внешней интеграции и испытаний на реальных студентах.',21,BD,b=True,w=1400)
s.end()
pr.save(ROOT/'presentation'/'Защита_Сроки.pptx')
images[0].save(ROOT/'presentation'/'Защита_Сроки.pdf',save_all=True,append_images=images[1:],resolution=120.0)
# A small montage used only for QA during generation.
thumbs=[]
for im in images:
  im2=im.copy();im2.thumbnail((400,225));thumbs.append(im2)
mont=Image.new('RGB',(1200,900),'#FFFFFF')
for i,im in enumerate(thumbs):mont.paste(im,((i%3)*400,(i//3)*225))
mont.save(ROOT/'presentation'/'deck-preview.png')
