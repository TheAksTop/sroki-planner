from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from datetime import date,timedelta
import math,re
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent/'mockups'
OUT.mkdir(exist_ok=True)
FONT='/usr/share/fonts/truetype/artifacts/inter/Inter_400Regular.ttf'
BOLD='/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf'
BG='#F5F7FC';W='#FFFFFF';INK='#17223B';MUT='#596984';BORDER='#E2E8F1';BLUE='#3258D6';BD='#2243B5';PALE='#EFF3FF';RED='#B02C3A';RBG='#FDECEF';ORANGE='#9B5C12';OBG='#FFF2D6';GREEN='#17734C';GBG='#E8F6EE';PURPLE='#9951A0';TEAL='#147D73'
def ff(n,b=False):return ImageFont.truetype(BOLD if b else FONT,n)
def tx(d,x,y,s,n=15,c=INK,b=False,anchor=None):
    s=s.replace("＋","+")
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n) if any(ch in s for ch in '▦☷▣✎✦≡') else ff(n,b)
    d.text((x,y),s,font=font,fill=c,anchor=anchor)
def box(d,x,y,w,h,r=12,fill=W,stroke=None,sw=1):d.rounded_rectangle((x,y,x+w,y+h),r,fill=fill,outline=stroke,width=sw)
def line(d,a,b,c=BORDER,w=1):d.line([a,b],fill=c,width=w)
def dot(d,x,y,c,r=5):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def svgcheck(d,x,y,s=1,col=W):d.line([(x,y+8*s),(x+7*s,y+15*s),(x+20*s,y)],fill=col,width=max(2,round(3*s)),joint='curve')
def brand(d,x,y,small=False):
    sz=35 if small else 45
    box(d,x,y,sz,sz,11 if small else 14,BLUE)
    svgcheck(d,x+sz*.24,y+sz*.21,sz/45,W)
    tx(d,x+sz+10,y-1,'сроки.',26 if small else 32,INK,True)
    tx(d,x+sz+10,y+sz-13,'учебный планировщик',9 if small else 11,MUT)
def button(d,x,y,w,h,s,primary=True,n=14):
    box(d,x,y,w,h,12,BLUE if primary else W,None if primary else BORDER)
    tx(d,x+w/2,y+h/2,s,n,W if primary else INK,True,'mm')
def rr(d,x,y,w,h,title,course,day,high=False,late=False):
    box(d,x,y,w,h,12,W,BORDER)
    box(d,x+13,y+20,24,24,8,W,'#99A8C0',2)
    tx(d,x+50,y+12,title,14,INK,True)
    color={'Анализ данных':BLUE,'Интерфейсы':PURPLE,'Машинное обучение':TEAL}.get(course,MUT)
    dot(d,x+54,y+42,color,4);tx(d,x+65,y+35,course,11,MUT)
    if high:
      bx=x+65+int(d.textlength(course,font=ff(11)))+9
      box(d,bx,y+32,62,17,5,RBG);tx(d,bx+5,y+35,'Высокий',9,RED,True)
    tx(d,x+w-48,y+h/2,day,11,RED if late else MUT,True,'rm')
    tx(d,x+w-22,y+h/2,'✎',17,MUT,False,'mm')
def metric(d,x,y,w,label,value,color,bg,icon):
    box(d,x,y,w,88,12,W,BORDER)
    box(d,x+17,y+22,43,43,13,bg)
    tx(d,x+38.5,y+43.5,icon,22,color,True,'mm')
    tx(d,x+76,y+16,str(value),26,INK,True);tx(d,x+76,y+53,label,12,MUT)
def gradient_card(im,x,y,w,h,mobile=False):
    gr=Image.new('RGB',(w,h))
    draw=ImageDraw.Draw(gr)
    a=(38,69,183);b=(71,104,223)
    for i in range(w):
      t=i/(w-1);c=tuple(round(a[k]*(1-t)+b[k]*t) for k in range(3));draw.line((i,0,i,h),fill=c)
    for r in [83,110,140,170]:
      cx=w+25; cy=-20
      draw.ellipse((cx-r,cy-r,cx+r,cy+r),outline='#6B82E4',width=1)
    mask=Image.new('L',(w,h),0);ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),20,fill=255)
    im.paste(gr,(x,y),mask)
    d=ImageDraw.Draw(im)
    pad=20 if mobile else 30
    tx(d,x+pad,y+22,'ВАШ ПРОГРЕСС',10 if mobile else 11,'#DCE6FF',True)
    if mobile:
      tx(d,x+pad,y+45,'Начните с',20,W,True);tx(d,x+pad,y+70,'просроченной задачи',17,W,True)
      tx(d,x+pad,y+100,'Готово 1 из 6 задач',12,'#E1E9FF');tx(d,x+pad,y+h-28,'К задачам →',12,W,True)
    else:
      tx(d,x+pad,y+48,'Начните с просроченной задачи',27,W,True)
      tx(d,x+pad,y+89,'Выполнено задач: 1 из 6. Один маленький шаг сегодня упрощает завтра.',13,'#E1E9FF')
      tx(d,x+pad,y+h-39,'Перейти к задачам →',13,W,True)
    rs=78 if mobile else 123;rx=x+w-pad-rs;ry=y+(h-rs)//2
    d.ellipse((rx,ry,rx+rs,ry+rs),fill='#8498E7')
    d.pieslice((rx,ry,rx+rs,ry+rs),-90,-29,fill=W)
    t=6 if mobile else 8
    d.ellipse((rx+t,ry+t,rx+rs-t,ry+rs-t),fill='#3D5FD6')
    tx(d,rx+rs/2,ry+rs/2-6,'17%',24 if mobile else 33,W,True,'mm');tx(d,rx+rs/2,ry+rs/2+21 if not mobile else ry+rs/2+15,'выполнено',9 if mobile else 11,'#E2EBFF',False,'mm')
def desktop():
    im=Image.new('RGB',(1440,940),BG);d=ImageDraw.Draw(im)
    d.rectangle((0,0,250,940),fill=W);line(d,(249,0),(249,940))
    brand(d,28,32);button(d,21,110,208,44,'＋ Новая задача')
    tx(d,32,180,'ПРОСТРАНСТВО',10,MUT,True)
    box(d,21,201,208,44,12,'#E9F0FF')
    for y,label,mark,c in [(215,'Обзор','▦',BD),(264,'Все задачи','☷',MUT),(313,'Календарь','▣',MUT)]:
      tx(d,34,y,mark,17,c,True);tx(d,64,y+2,label,14,c,True)
    tx(d,198,266,'5',11,MUT)
    tx(d,32,370,'ПРЕДМЕТЫ',10,MUT,True)
    for y,label,c,n in [(399,'Анализ данных',BLUE,2),(448,'Интерфейсы',PURPLE,2),(497,'Машинное обучение',TEAL,1),(546,'Другие предметы',MUT,0)]:
      dot(d,40,y+8,c,4);tx(d,55,y,label,12,MUT,True);tx(d,211,y,str(n),11,MUT,False,'ra')
    line(d,(21,854),(229,854));box(d,21,874,38,38,11,GBG);dot(d,40,893,GREEN,5);tx(d,70,879,'Личный режим',12,INK,True);tx(d,70,897,'Данные на устройстве',10,MUT)
    tx(d,292,41,'МОЯ УЧЁБА',10,BLUE,True);line(d,(394,33),(394,54));tx(d,410,38,'Среда, 23 декабря',13,MUT)
    button(d,1219,29,179,44,'＋ Новая задача')
    tx(d,292,92,'Учёба под контролем',35,INK,True);tx(d,292,144,'Один план вместо разрозненных списков. Сфокусируйтесь на ближайших шагах.',14,MUT)
    gradient_card(im,292,183,1106,172)
    d=ImageDraw.Draw(im)
    metric(d,292,377,360,'В работе',5,BLUE,PALE,'☷')
    metric(d,665,377,360,'Просрочено',1,ORANGE,OBG,'!')
    metric(d,1038,377,360,'Готово',1,GREEN,GBG,'✓')
    box(d,292,479,694,411,20,W,BORDER);tx(d,313,500,'Приоритетные задачи',20,INK,True);tx(d,313,528,'От ближайшего срока к дальнему',12,MUT);tx(d,960,510,'Все задачи →',13,BLUE,True,'ra')
    rows=[('Проверить и описать датасет','Анализ данных','Вчера',True,True),('Собрать структуру презентации','Интерфейсы','Сегодня',True,False),('Проверить метрики модели','Машинное обучение','25 дек.',False,False),('Сверить SQL и pandas','Анализ данных','27 дек.',False,False),('Подготовить демонстрацию интерфейса','Интерфейсы','29 дек.',False,False)]
    for i,row in enumerate(rows):rr(d,313,555+i*64,652,57,*row)
    box(d,1004,479,394,411,20,W,BORDER);tx(d,1026,500,'Ближайшая неделя',20,INK,True);tx(d,1026,528,'23 дек. – 29 дек.',12,MUT);tx(d,1377,510,'Календарь →',12,BLUE,True,'ra')
    for i,(num,day) in enumerate(zip(range(23,30),['ср','чт','пт','сб','вс','пн','вт'])):
      x=1026+i*50
      box(d,x,557,44,63,10,BLUE if i==0 else '#F3F6FC');tx(d,x+22,569,day,10,W if i==0 else MUT,False,'ma');tx(d,x+22,588,str(num),14,W if i==0 else INK,True,'ma')
      if i in (0,2,4,6):dot(d,x+22,611,W if i==0 else BLUE,2)
    line(d,(1026,637),(1377,637));tx(d,1026,650,'Скоро',15,INK,True);tx(d,1377,651,'4 за 7 дней',11,MUT,False,'ra')
    for i,(n,s,c) in enumerate([(23,'Собрать структуру презентации','Интерфейсы'),(25,'Проверить метрики модели','Машинное обучение'),(27,'Сверить SQL и pandas','Анализ данных')]):
      y=681+i*53;box(d,1026,y,40,43,10,PALE);tx(d,1046,y+7,str(n),16,BLUE,True,'ma');tx(d,1046,y+26,'ДЕК',9,BLUE,True,'ma');tx(d,1075,y+4,s,12,INK,True);tx(d,1075,y+24,c,11,MUT)
    box(d,1026,844,350,31,9,'#F1F5FF');tx(d,1036,853,'✦  Начните с одного маленького шага.',11,BD,True)
    return im
def mobile():
    im=Image.new('RGB',(390,1098),BG);d=ImageDraw.Draw(im)
    d.rectangle((0,0,390,103),fill=W);brand(d,15,12,True)
    for x,s,sel in [(16,'▦  Обзор',True),(137,'☷  Все задачи',False),(263,'▣  Календарь',False)]:
      box(d,x,60,112,35,11,'#E9F0FF' if sel else W);tx(d,x+56,77,s,11,BD if sel else MUT,True,'mm')
    tx(d,15,125,'МОЯ УЧЁБА',9,BLUE,True);tx(d,15,141,'Среда, 23 декабря',10,MUT);button(d,238,119,137,42,'＋ Новая задача',n=12)
    tx(d,15,183,'Учёба под контролем',28,INK,True);tx(d,15,222,'Один план вместо разрозненных списков.',12,MUT)
    gradient_card(im,15,252,360,161,True);d=ImageDraw.Draw(im)
    for i,(v,l,c,b,icon) in enumerate([(5,'В работе',BLUE,PALE,'☷'),(1,'Просрочено',ORANGE,OBG,'!'),(1,'Готово',GREEN,GBG,'✓')]):
      x=15+i*122;box(d,x,426,116,93,12,W,BORDER);box(d,x+10,437,27,27,8,b);tx(d,x+23.5,451,icon,16,c,True,'mm');tx(d,x+10,472,str(v),20,INK,True);tx(d,x+10,499,l,10,MUT)
    box(d,15,537,360,425,20,W,BORDER);tx(d,29,553,'Приоритетные задачи',18,INK,True);tx(d,29,577,'От ближайшего срока к дальнему',11,MUT)
    entries=[('Проверить и описать датасет','Анализ данных','Вчера',BLUE,RED),('Собрать структуру презентации','Интерфейсы','Сегодня',PURPLE,ORANGE),('Проверить метрики модели','Машинное обучение','25 дек.',TEAL,MUT),('Сверить SQL и pandas','Анализ данных','27 дек.',BLUE,MUT),('Подготовить демонстрацию','Интерфейсы','29 дек.',PURPLE,MUT)]
    for i,(s,c,day,cc,dc) in enumerate(entries):
      y=602+i*68;box(d,28,y,334,61,12,W,BORDER);box(d,39,y+18,22,22,7,W,'#99A8C0',1)
      tx(d,70,y+10,s,11,INK,True);dot(d,74,y+41,cc,3);tx(d,82,y+35,c,9,MUT);tx(d,348,y+36,day,10,dc,True,'ra')
    box(d,15,979,360,102,20,W,BORDER);tx(d,29,996,'Ближайшая неделя',18,INK,True)
    for i,n in enumerate(range(23,30)):
      x=29+i*48;box(d,x,1032,42,35,9,BLUE if i==0 else '#F3F6FC');tx(d,x+21,1049,str(n),13,W if i==0 else INK,True,'mm')
    return im
def modal(base):
    im=base.copy().convert('RGBA');over=Image.new('RGBA',im.size,(23,34,59,100));im=Image.alpha_composite(im,over).convert('RGB');d=ImageDraw.Draw(im)
    x,y,w,h=465,158,510,580;box(d,x,y,w,h,20,W)
    tx(d,x+27,y+27,'ПЛАНИРУЙ ПРОЩЕ',10,BLUE,True);tx(d,x+27,y+53,'Новая задача',25,INK,True);tx(d,x+w-42,y+40,'×',25,MUT,False,'mm')
    def field(x,y,w,label,value,sub=False):
      tx(d,x,y,label,12,INK,True);box(d,x,y+24,w,44,10,W,'#C6D1E2');tx(d,x+12,y+39,value,14,MUT if sub else INK)
    field(x+27,y+109,456,'Название *','Подготовить защиту')
    field(x+27,y+191,456,'Предмет','Интерфейсы   ▾')
    field(x+27,y+273,220,'Срок *','29.12.2026');field(x+263,y+273,220,'Приоритет','Высокий   ▾')
    tx(d,x+27,y+356,'Заметка',12,INK,True);box(d,x+27,y+380,456,83,10,W,'#C6D1E2');tx(d,x+39,y+394,'Сначала проверить сценарий',14,INK)
    button(d,x+256,y+500,103,43,'Отмена',False);button(d,x+367,y+500,116,43,'Сохранить')
    return im
def flow():
    im=Image.new('RGB',(1400,620),BG);d=ImageDraw.Draw(im)
    tx(d,42,30,'Основной сценарий',30,INK,True)
    tx(d,42,76,'Путь от дедлайна до завершённой задачи',15,MUT)
    def node(x,y,w,h,title,subtitle=None,col=W):
        box(d,x,y,w,h,14,col,None if col==BLUE else BORDER)
        tx(d,x+w/2,y+22 if subtitle else y+h/2,title,16,W if col==BLUE else INK,True,'mm')
        if subtitle:tx(d,x+w/2,y+49,subtitle,12,'#DCE6FF' if col==BLUE else MUT,False,'mm')
    def arrow(x1,y1,x2,y2,label=None):
        line(d,(x1,y1),(x2,y2),'#7D90C2',3)
        a=math.atan2(y2-y1,x2-x1);pts=[(x2,y2),(x2-10*math.cos(a-.55),y2-10*math.sin(a-.55)),(x2-10*math.cos(a+.55),y2-10*math.sin(a+.55))]
        d.polygon(pts,fill='#7D90C2')
        if label:tx(d,(x1+x2)/2,(y1+y2)/2-17,label,11,MUT,True,'mm')
    node(42,155,190,76,'Обзор','или календарь',BLUE);arrow(232,193,275,193)
    node(275,155,190,76,'Новая задача','форма');arrow(465,193,508,193)
    node(508,155,200,76,'Ввод данных','название + дата');arrow(708,193,751,193)
    pts=[(835,141),(921,193),(835,245),(751,193)];d.polygon(pts,fill=OBG,outline='#EACD86')
    tx(d,835,183,'Поля',15,ORANGE,True,'mm');tx(d,835,203,'валидны?',15,ORANGE,True,'mm')
    arrow(921,193,974,193,'Да');node(974,155,190,76,'Сохранить','localStorage',BLUE);arrow(1164,193,1203,193)
    node(1203,155,160,76,'Список','обновлён')
    arrow(835,245,835,305,'Нет');node(718,305,234,67,'Исправить поля','показать подсказку')
    line(d,(718,338),(608,338),'#7D90C2',3);arrow(608,338,608,231)
    line(d,(1283,231),(1283,433),'#7D90C2',3);arrow(1283,433,1170,433)
    node(984,395,186,76,'Найти','поиск/фильтр')
    arrow(984,433,925,433);node(739,395,186,76,'Выполнить','отметка',BLUE)
    arrow(739,433,691,433);node(490,395,201,76,'Готово','прогресс обновлён')
    box(d,42,499,1321,83,14,PALE);tx(d,60,519,'Альтернативы',15,BD,True);tx(d,60,547,'Редактировать → та же форма  •  Удалить → подтверждение  •  Вернуть в работу → список  •  Отмена → без изменений',15,INK)
    return im
base=desktop();base.save(OUT/'overview-desktop.png');mobile().save(OUT/'overview-mobile.png');modal(base).save(OUT/'task-form.png');flow().save(OUT/'user-flow.png')
