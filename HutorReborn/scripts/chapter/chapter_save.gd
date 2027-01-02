extends RefCounted
## Versioned Variant data only (no object deserialization), atomic replacement.
const VERSION := 7
const COMMUNITY=preload("res://scripts/living/community.gd")
const SOURCES = {1:"user://chapter_i/",2:"user://hutor_v41/chapter_i/",3:"user://hutor_v51/chapter_i/",4:"user://hutor_v52/chapter_i/",5:"user://hutor_v54/chapter_i/",6:"user://hutor_v60/chapter_i/"}
const PREFIX = {1:"import_",2:"v41_",3:"v51_",4:"v52_",5:"v54_",6:"v60_"}
const ROOT := "user://hutor_v70/chapter_i/"
const SLOTS := ["manual","checkpoint"]
const FIELDS=["scene","desired_scene","position","mode","activity","index","until","updated","travel_end","hop","goal","block","block_stamp","snapshot_stamp","parked_at","portal_direction","portal_target","portal_blocked","pending_entry","event_counts"]
static func digest(bytes:PackedByteArray) -> PackedByteArray:
    var hash:=HashingContext.new();hash.start(HashingContext.HASH_SHA256);hash.update(bytes);return hash.finish()
static func path(test:bool,slot:String) -> String:
    if slot not in SLOTS and slot not in ["import_manual","import_checkpoint","v41_manual","v41_checkpoint","v51_manual","v51_checkpoint","v52_manual","v52_checkpoint","v54_manual","v54_checkpoint","v60_manual","v60_checkpoint"]:return ""
    return ROOT+("test/" if test else "normal/")+slot+".save"
static func exists(test:bool,slot:String="manual") -> bool:return FileAccess.file_exists(path(test,slot))
static func write(chapter:Node,slot:String) -> Error:
    if slot not in ["manual","checkpoint"]:return ERR_INVALID_PARAMETER
    var travel:Node=chapter.travel;var life:Node=chapter.life;var world:Node2D=travel.active_world
    if not is_instance_valid(world) or travel.busy:return ERR_BUSY
    var people:Dictionary={}
    for id in life.states:
        var r:RefCounted=life.states[id];var row:Dictionary={}
        for field in FIELDS:row[field]=r.get(field)
        row.snapshot=r.snapshot.duplicate(true);row.snapshot.erase("definition")
        if r.actor.is_inside_tree() and not r.actor.has_meta("chapter_reserved"):
            row.position=r.actor.position;row.index=r.actor.step_index
            row.snapshot={"state":int(r.actor.state),"wait_left":r.actor.wait_left}
            row.snapshot_stamp=r.block_stamp;row.parked_at=life.clock.absolute_minutes
        row.rng=r.actor._rng.state;people[String(id)]=row
    var value:Dictionary={"version":VERSION,"chapter":chapter.state.pack(),"location":String(travel.active_id),"position":world.player.position,"facing":world.player.facing,"minute":life.clock.absolute_minutes,"people":people}
    return _store(path(chapter.test_mode,slot),value)

static func _store(file_path:String,value:Dictionary) -> Error:
    var error:=DirAccess.make_dir_recursive_absolute(file_path.get_base_dir())
    if error!=OK:return error
    var f:=FileAccess.open(file_path+".tmp",FileAccess.WRITE)
    if not f:return FileAccess.get_open_error()
    var bytes:=var_to_bytes(value)
    f.store_buffer("HTR7".to_utf8_buffer());f.store_32(bytes.size());f.store_buffer(digest(bytes));f.store_buffer(bytes)
    f.flush();var status:=f.get_error();f.close()
    if status!=OK:return status
    # Keep the previous complete save until replacement succeeds, including Windows.
    var backup:=file_path+".bak"
    if FileAccess.file_exists(backup):DirAccess.remove_absolute(backup)
    if FileAccess.file_exists(file_path):
        error=DirAccess.rename_absolute(file_path,backup)
        if error!=OK:return error
    error=DirAccess.rename_absolute(file_path+".tmp",file_path)
    if error!=OK and FileAccess.file_exists(backup):DirAccess.rename_absolute(backup,file_path)
    return error
static func read(test:bool,slot:String) -> Dictionary:
    var file_path:=path(test,slot)
    if file_path.is_empty():return {}
    return _decode(file_path,VERSION)

static func legacy_path(test:bool,slot:String,version:int=1) -> String:
    if slot not in SLOTS:return ""
    if not SOURCES.has(version):return ""
    return SOURCES[version]+("test/" if test else "normal/")+slot+".save"

# Read-only source. Content-addressed backups and separate destination slots
# keep manual/checkpoint untouched even when importing multiple times.
static func import_legacy(test:bool,slot:String,version:int=1) -> Error:
    if slot not in SLOTS:return ERR_INVALID_PARAMETER
    if not SOURCES.has(version):return ERR_INVALID_PARAMETER
    var source:=legacy_path(test,slot,version)
    var value:=_decode(source,version)
    if value.is_empty():return ERR_FILE_CORRUPT
    var dir:=ROOT+"backups/"+("test/" if test else "normal/")
    var status:=DirAccess.make_dir_recursive_absolute(dir)
    if status!=OK:return status
    var checksum:=FileAccess.get_sha256(source)
    if checksum=="":return ERR_FILE_CANT_READ
    var backup:=dir+slot+"-"+checksum+".save"
    if not FileAccess.file_exists(backup):
        status=DirAccess.copy_absolute(source,backup)
        if status!=OK:return status
    if FileAccess.get_sha256(backup)!=checksum:return ERR_FILE_CORRUPT
    value=_decode(backup,version)
    if value.is_empty():return ERR_FILE_CORRUPT
    value.version=VERSION
    if version<3:value.chapter.equipment={}
    if version<4:value.chapter.development={}
    if version<5:value.chapter.economy=preload("res://scripts/economy/data.gd").fresh()
    var old=preload("res://scripts/chapter/chapter_state.gd").new()
    if not old.unpack(value.chapter):return ERR_FILE_CORRUPT
    if version<6:COMMUNITY.observe(old,int(value.minute))
    value.chapter.living=old.living
    return _store(path(test,PREFIX[version]+slot),value)

static func _decode(file_path:String,version:int) -> Dictionary:
    var f:=FileAccess.open(file_path,FileAccess.READ)
    if not f or f.get_length()<40 or f.get_length()>4000000:return {}
    if f.get_buffer(4).get_string_from_utf8()!="HTR7":return {}
    var size:=f.get_32()
    if size!=f.get_length()-40:return {}
    var checksum:=f.get_buffer(32);var bytes:=f.get_buffer(size)
    if digest(bytes)!=checksum:return {}
    var value:Variant=bytes_to_var(bytes)
    if not value is Dictionary or not value.has_all(["version","chapter","location","position","facing","minute","people"]):return {}
    if not value.version is int or value.version!=version:return {}
    if not value.chapter is Dictionary or not value.people is Dictionary:return {}
    if not value.position is Vector2 or not value.position.is_finite():return {}
    if not _number(value.minute) or value.minute<0 or value.minute>1e10:return {}
    if not value.facing is String or value.facing not in [&"left",&"right",&"up",&"down"]:return {}
    if not value.location is String or value.location not in ["","inn","elder","herbalist","woodcutter","old_man","storehouse","logging_camp","abandoned"]:return {}
    var state:Dictionary=value.chapter
    for k in ["health","money"]:
        if not state.get(k) is int:return {}
    if not state.get("journal") is Array:return {}
    for line in state.journal:
        if not line is String:return {}
    var types:={"items":TYPE_INT,"flags":TYPE_BOOL,"trust":TYPE_INT,"decisions":TYPE_STRING,"clues":TYPE_STRING}
    for k in types:
        if not state.get(k) is Dictionary:return {}
        for key in state[k]:
            if typeof(key) not in [TYPE_STRING,TYPE_STRING_NAME] or typeof(state[k][key])!=types[k]:return {}
    if version>=6:
        if not state.has("living"):return {}
    elif state.has("living"):return {}
    if version>=5:
        if not state.has("economy"):return {}
    elif state.has("economy"):return {}
    if version>=4:
        if not state.get("development") is Dictionary:return {}
    elif state.has("development"):return {}
    if version>=3:
        if not state.get("equipment") is Dictionary:return {}
    elif state.has("equipment"):return {}
    var probe:RefCounted=preload("res://scripts/chapter/chapter_state.gd").new()
    if not probe.unpack(state):return {}
    var registry:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/life/registry.json"))
    if value.people.size()!=registry.residents.size():return {}
    for resource in registry.residents:
        var profile:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(resource))
        var row:Variant=value.people.get(profile.id)
        profile.blocks.append_array(preload("res://scripts/living/village.gd").visits.get(profile.id,[]))
        if not _resident_valid(row,profile.blocks):return {}
    return value

static func _number(x:Variant) -> bool:
    return (x is float or x is int) and is_finite(x)

static func _resident_valid(row:Variant,blocks:Array) -> bool:
    if not row is Dictionary or not row.has_all(FIELDS) or not row.has_all(["snapshot","rng"]):return false
    if not row.block is Dictionary or not row.snapshot is Dictionary or not row.event_counts is Dictionary:return false
    if not row.index is int or row.index<0 or not row.rng is int or not row.pending_entry is bool:return false
    for k in ["position","goal","portal_direction","portal_target"]:
        if not row[k] is Vector2 or not row[k].is_finite():return false
    for k in ["until","updated","travel_end","block_stamp","parked_at","portal_blocked"]:
        if not _number(row[k]):return false
    if not row.snapshot_stamp is float or is_nan(row.snapshot_stamp):return false
    for k in ["scene","desired_scene","hop","activity","mode"]:
        if not row[k] is StringName:return false
    if row.mode not in [&"local",&"travel",&"boundary_in",&"boundary_out",&"offsite"]:return false
    var places:Array=[&"village"]
    for block in blocks:places.append(StringName(block.scene))
    if row.scene not in places or row.desired_scene not in places:return false
    if row.hop!=&"" and row.hop not in places:return false
    if row.mode==&"travel" and row.hop==&"":return false
    if row.block not in blocks or row.index>=row.block.activities.size():return false
    for k in row.event_counts:
        if not row.event_counts[k] is int:return false
    if not row.snapshot.is_empty():
        if not row.snapshot.get("state") is int or row.snapshot.state<0 or row.snapshot.state>5:return false
        if not _number(row.snapshot.get("wait_left")):return false
    return true
