extends RefCounted
static var cfg:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/combat/tactics.json"))
var rules:Dictionary=cfg.rules
var units={}
var rain=false
var night=false
var fog=false
var build={}
var worn={}
var kit={}
var board:Array=cfg.board.duplicate()
func tile(p:Vector2i):
    if p.y<0 or p.y>=board.size() or p.x<0 or p.x>=board[p.y].length():return "#"
    return board[p.y][p.x]
func occupant(p):
    for u in units.values():
        if u.alive() and u.cell==p:return u
    return null
func dist(a,b):
    return maxi(abs(a.x-b.x),abs(a.y-b.y))
func clear(a,b):
    # Integer supercover. No shot through the corner of two touching rocks.
    var d=b-a
    var n=abs(d.x)
    var m=abs(d.y)
    var dx=Vector2i(sign(d.x),0)
    var dy=Vector2i(0,sign(d.y))
    var x=0
    var y=0
    while x<n or y<m:
        var cross=(1+2*x)*m-(1+2*y)*n
        if cross==0 and tile(a+dx)=="#" and tile(a+dy)=="#":return false
        if cross<=0:a+=dx;x+=1
        if cross>=0:a+=dy;y+=1
        if tile(a)=="#":return false
    return true
func weapon(u):return cfg.weapons[u.weapon]
func sight(u):
    var lit=u.team==0 and (worn.get("off_hand")=="lantern" or kit.get("effect")=="torch")
    return int(rules.night_visibility if night and not lit and u.kind in ["hans","mercenary"] else rules.visibility)+int(build.get("perception",0) if u.team==0 else 0)-int(fog)
func in_range(u,p,t):
    var d=dist(p,t.cell)
    return d>=weapon(u).get("min",1) and d<=min(weapon(u).range,sight(u)) and clear(p,t.cell)
func cost(u,p):
    var kind=tile(p)
    var value=int(cfg.tiles[kind][1])
    if kind=="m" and rain:value+=int(rules.rain_cost)
    if kind=="m" and u.team==0 and (worn.get("feet")=="boots" or build.has("survival")):value=1
    return (1 if u.kind=="spirit" else value)+(int(rules.slow_cost) if u.states.has("slow") else 0)
func routes(u,limit=99):
    # Cheapest AP path per cell. Keep danger separately so the AI may detour.
    var found={u.cell:{"cost":0,"path":[],"danger":0}}
    var queue=[u.cell]
    while queue:
        var p=queue.pop_front()
        var src=found[p]
        for step in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
            var q=p+step
            if tile(q)=="#" or occupant(q):continue
            var price=src.cost+cost(u,q)
            if price>limit:continue
            var danger=src.danger+int(tile(q) in ["v","f"])
            if found.has(q) and (found[q].cost<price or (found[q].cost==price and found[q].danger<=danger)):continue
            found[q]={"cost":price,"path":src.path+[q],"danger":danger}
            queue.append(q)
    return found
func approach(u,target):
    var paths=routes(u)
    var best=INF
    var dest=u.cell
    for p in paths:
        if not in_range(u,p,target):continue
        var score=paths[p].cost+paths[p].danger*cfg.ai.auto_danger
        if score<best:
            best=score
            dest=p
    var plan=paths[dest]
    var route=[]
    var total=0
    for p in plan.path:
        if total+cost(u,p)>u.ap:break
        total+=cost(u,p)
        route.append(p)
    return {"cost":total,"path":route,"arrives":best<INF and total==plan.cost}
