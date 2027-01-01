extends RefCounted

static func read(file:String) -> Dictionary:
    return JSON.parse_string(FileAccess.get_file_as_string("res://data/economy/"+file+".json"))

static var goods := read("goods")
static var market := read("market")
static var craft := read("craft")
static var spots := read("spots")

static func fresh() -> Dictionary:
    return {"shops":{}, "jobs":{}, "depleted":{}, "effect":""}

static func valid(data:Variant) -> bool:
    if not data is Dictionary or not data.get("effect") is String:return false
    if data.effect!="" and goods.get(data.effect,{}).get("buff",{}).is_empty():return false
    for field in ["shops","jobs","depleted"]:
        if not data.get(field) is Dictionary:return false
        for id in data[field]:
            if not id is String:return false
            var row = data[field][id]
            if field=="depleted":
                if not spots.has(id) or not row is int or row<0:return false
                continue
            if not market.shops.has(id):return false
            if field=="jobs":
                if not row is int or row<0:return false
                continue
            if not row is Dictionary or not row.get("stock") is Dictionary:return false
            for k in ["period","money"]:
                if not row.get(k) is int or row[k]<0:return false
            for key in row.stock:
                if key not in market.shops[id].stock and key not in market.shops[id].accept:return false
                if not row.stock[key] is int or row.stock[key]<0:return false
    return true
