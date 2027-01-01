"""Regenerate the schedule and incident tables from production data."""
from pathlib import Path
import json
out=Path(__file__).resolve().parents[1]
data=out.parent/'HutorReborn'/'data'
def read(name):return json.loads((data/(name+'.json')).read_text())
def hm(n):return '%02d:%02d'%divmod(n,60)
def days(b):return 'ежедневно' if len(b['days'])==7 else ', '.join(str(i+1) for i in b['days'])
who=dict(elder='Староста',old_man='Старик с трубкой',herbalist='Травница',herbalist_brother='Брат травницы',woodcutter='Дровосек',woodcutter_son='Сын дровосека',woodcutter_wife='Жена дровосека',innkeeper='Трактирщик',innkeeper_wife='Хозяйка трактира')
places=dict(elder='Дом старосты',old_man='Дом старика',herbalist='Дом травницы',woodcutter='Дом дровосека',inn='Трактир',village='Деревня',logging='Вырубка',storehouse='Склад')
req={'':'по календарю','once':'один раз','wolves_near':'волки на тропе','wolves_clear':'староста знает о решении','rain':'дождь','camp_done':'староста знает о вырубке','wolves':'брат слышал весть о волках'}
labels={
  "arrange_dishes": "расставляет посуду",
  "brew": "варит отвар",
  "carry_wood": "носит дрова",
  "check_hearth": "проверяет огонь",
  "check_supplies": "считает запасы",
  "chop": "рубит лес",
  "clean": "убирает",
  "clean_tables": "убирает со столов",
  "common_store": "проверяет склад",
  "cook": "готовит еду",
  "cut_food": "режет продукты",
  "dry_plants": "сушит сбор",
  "family_meal": "семейный ужин",
  "garden_work": "работает в огороде",
  "gather": "собирает травы",
  "home_play": "играет дома",
  "home_rest": "отдыхает",
  "household": "хлопочет по дому",
  "inspect_plants": "осматривает растения",
  "inspect_square": "обходит площадь",
  "inspect_well": "проверяет колодец",
  "kitchen": "работает на кухне",
  "kneel_toy": "играет на земле",
  "look_at_hans": "смотрит на Ганса",
  "meet_worker": "встречает напарника",
  "near_mother": "рядом с матерью",
  "pause_counter": "отдыхает за стойкой",
  "pause_kitchen": "делает перерыв",
  "play_stick": "играет с палкой",
  "polish_dishes": "натирает посуду",
  "ponder": "размышляет",
  "prepare_inn": "открывает трактир",
  "prepare_work": "готовится к работе",
  "read_documents": "читает бумаги",
  "read_old_papers": "разбирает старые записи",
  "rest_after_work": "отдыхает с работы",
  "rest_by_hearth": "греется у огня",
  "rest_night": "ночной отдых",
  "return_yard": "возвращается во двор",
  "run_path": "бежит по тропе",
  "run_to_tree": "бежит к дереву",
  "run_yard": "бегает во дворе",
  "serve": "накрывает на стол",
  "serve_food": "подаёт еду",
  "sit_and_smoke": "курит трубку",
  "slow_walk": "прогуливается",
  "sort_herbs": "сортирует травы",
  "sweep_floor": "подметает пол",
  "sweep_yard": "подметает двор",
  "take_tool": "берёт инструмент",
  "take_tray": "берёт поднос",
  "visit_mother": "идёт к матери",
  "visit_tables": "обходит столы",
  "watch_child": "следит за сыном",
  "watch_hans": "наблюдает за Гансом",
  "watch_village": "наблюдает за двором",
  "wipe_mug": "протирает кружку",
  "work_break": "обеденный перерыв",
  "write_journal": "ведёт записи"
}
visits=read('living/visits')
notes=['''# Расписание Кривой Сосны

Первый день начинается для Ганса в 17:20. После седьмого дня цикл повторяется. Указано начало занятия или выхода в путь. До места ещё надо дойти. Время прихода зависит от маршрута и занятости прохода. В доме можно застать нескольких собеседников за общим делом. Некоторые поручения первой главы удерживают жителя в сцене до завершения разговора.

| Житель | Основные смены и места | 
|---|---|'''.rstrip().replace('| \n','|\n')]
for id,name in who.items():
 blocks=read('life/residents/'+id)['blocks']
 notes.append('| '+name+' | '+'<br>'.join(hm(b['start'])+' · '+places[b['scene']]+' · '+', '.join(dict.fromkeys(labels.get(a['id'],a['id']) for a in b['activities'])) for b in blocks)+' |')
notes.append('''
## Визиты и перерывы

При совпадении действует первый подходящий интервал в таблице для данного жителя. В конце визита возобновляется базовый распорядок. Внешние условия проверяются по игровым минутам.

| Житель | Дни | Время | Где | Занятие | Условие |
|---|---|---|---|---|---|''')
for id,name in who.items():
 for b in visits[id]:
  notes.append('| '+' | '.join([name,days(b),hm(b['start'])+'–'+hm(b['end']),places[b['scene']],b['label'],req[b['condition']]])+' |')
notes.append('''
## Местные события

Часы относятся к моменту события. Последний столбец показывает изменение запаса торговца и срок действия местного эффекта в минутах. Датой начала управляет общий календарь. Пропущенные во сне сцены не показываются задним числом. При новом дне магазин переходит на обычную дневную поставку.

| Код | Дни | Время | Где | Условие | Происшествие | Эффект |
|---|---|---|---|---|---|---|''')
effects=dict(purse='можно подобрать кошель',fuel='запрос хвороста',owl='крик филина',repair='заказ скобы',water='бочка с водой',tracks='прячут припасы',argument='спор за стойкой',scraps='лом в ящике склада',bench='верстак занят',caps='досрочный рост грибов',fire='печь занята',knocks='скрип и свет',watch='усилены огни',herbs='стол занят')
for key,b in read('living/events').items():
 result=[who[n]+' · '+k+' %+.0f'%v for n,row in b['stock'].items() for k,v in row.items()]
 if b['request']:result.append(effects[b['request']]+(' · %d мин'%b['duration'] if b['duration'] else ''))
 notes.append('| '+' | '.join([key,days(b),hm(b['minute']),places[b['scene']],req[b['condition']],b['text'],', '.join(result)])+' |')
notes.append('''
## Совместная работа

При встрече на месте работы, если хотя бы один занят помощью или оба на вырубке, пара может пополнить запас один раз в сутки.

| Участники | Где | Чей запас | Результат |
|---|---|---|---|''')
for pair,(loc1,loc2,shop,item,label) in read('living/cooperation').items():
 notes.append('| '+' | '.join([' и '.join(who[n] for n in pair.split('|')),', '.join(dict.fromkeys([places[loc1],places[loc2]])),who[shop],label+' +1 '+item])+' |')
(out/'CALENDAR.md').write_text('\n'.join(notes)+'\n')
