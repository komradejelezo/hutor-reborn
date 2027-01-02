extends Control
const STYLE=preload("res://scripts/combat/ui/style.gd")
const ARENA="res://scenes/combat/CombatTestArena.tscn"
const WORLD="res://scenes/world/krivaya_sosna/krivaya_sosna.tscn"
var error_label:Label
var opening:=false
func _ready() -> void:
    preload("res://scripts/input_setup.gd").ensure_actions()
    theme=STYLE.theme();STYLE.background(self)
    STYLE.label(self,"Х У Т О Р",Vector2(76,90),Vector2(650,70),58,true)
    STYLE.label(self,"ВОЗРОЖДЕНИЕ",Vector2(81,164),Vector2(600,42),26,true)
    STYLE.label(self,"За лесом всё ещё горят окна",Vector2(84,201),Vector2(620,28),15)
    STYLE.button(self,"Тактика · V7",Vector2(84,232),Vector2(330,39),func():open_scene("res://scenes/chapter/ForestEncounter.tscn"),"Волки, ратники, лесная нечисть. Без изменения главы.")
    STYLE.button(self,"Начать путь",Vector2(84,280),Vector2(330,48),func():get_node("/root/ChapterI").start_new(),"Новая игра · Глава I: Тени Кривой Сосны")
    STYLE.button(self,"Испытание боем",Vector2(84,340),Vector2(330,48),func():open_scene(ARENA),"Шесть отдельных столкновений. У каждого — свои бойцы и припасы")
    STYLE.button(self,"Выйти из игры",Vector2(84,400),Vector2(330,40),func():get_node("/root/AmbientDirector").request_shutdown())
    var chapter:Node=get_node("/root/ChapterI")
    var resume:=STYLE.button(self,"Продолжить главу",Vector2(480,280),Vector2(330,48),func():chapter.load_game(false))
    resume.disabled=not chapter.SAVE.exists(false)
    var checkpoint:=STYLE.button(self,"Контрольное сохранение",Vector2(480,340),Vector2(330,48),func():chapter.load_game(false,"checkpoint"))
    checkpoint.disabled=not chapter.SAVE.exists(false,"checkpoint")
    STYLE.button(self,"Тест главы I",Vector2(480,400),Vector2(330,40),func():chapter.ui.test_menu(),"Отдельный тестовый прогресс: шесть заданий и финал")
    STYLE.label(self,"Глава I · Тени Кривой Сосны    /    V7.0",Vector2(84,484),Vector2(700,24),12)
    error_label=STYLE.label(self,"",Vector2(84,450),Vector2(780,30),13)
    var ambient:Node=get_node("/root/AmbientDirector")
    var quality_button:=STYLE.button(self,"",Vector2(480,218),Vector2(330,40),ambient.cycle_quality)
    var refresh:=func():quality_button.text="Атмосфера · "+ambient.QUALITY_NAMES[ambient.quality]
    quality_button.pressed.connect(refresh)
    refresh.call()
    for version in chapter.SAVE.SOURCES:
        for slot in chapter.SAVE.SLOTS:
            var target:String=chapter.SAVE.PREFIX[version]+slot
            if FileAccess.file_exists(chapter.SAVE.legacy_path(false,slot,version)) or chapter.SAVE.exists(false,target):
                var label:String=["","Reborn","V4.1","V5.1","V5.2","V5.4","V6.0"][version]+" · "+("вручную" if slot=="manual" else "точка")
                STYLE.button(self,label,Vector2(480 if slot=="manual" else 652,-31+version*35),Vector2(158,34),_import.bind(slot,version,target),"Импортировать копию. Для записи в V7.0 нажмите F5.")
    get_tree().paused=false

func _import(slot:String,version:int,target:String) -> void:
    if opening:return
    var chapter:Node=get_node("/root/ChapterI")
    var source:String=chapter.SAVE.legacy_path(false,slot,version)
    if FileAccess.file_exists(source):
        var status:int=chapter.SAVE.import_legacy(false,slot,version)
        if status!=OK:
            error_label.text="Импорт отменён. Проверьте версию, целостность файла и место на диске."
            return
    opening=true
    chapter.load_imported(target, _import_failed)

func _import_failed() -> void:
    opening=false
    error_label.text="Не удалось загрузить копию. Исходное сохранение не изменено."

func open_scene(path:String) -> void:
    if opening:return
    if not ResourceLoader.exists(path,"PackedScene"):error_label.text="Не удалось открыть сцену. Проверьте ресурсы проекта.";return
    opening=true
    var code:=get_tree().change_scene_to_file(path)
    if code!=OK:opening=false;error_label.text="Не удалось открыть сцену ("+str(code)+")."
