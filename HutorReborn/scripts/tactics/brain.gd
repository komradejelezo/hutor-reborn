extends RefCounted
# Commands travel through the same preview and resolution path as the player's.
static func decide(b,auto_hero=false):
    var ai=b.cfg.ai
    var u=b.actor()
    var enemies=b.enemies(u)
    enemies.sort_custom(func(a,c):return a.hp+b.dist(a.cell,u.cell)<c.hp+b.dist(c.cell,u.cell))
    var target=enemies[0]
    if auto_hero:
        if u.hp<ai.heal_at and b.potions and b.preview("item","tincture").ok:return b.preview("item","tincture")
        for t in enemies:
            var hit=b.preview("attack",t.id)
            if hit.ok:return hit
        return b.preview("end")
    var human=u.kind=="mercenary"
    var spirit=u.kind=="spirit"
    var flee=(human or u.kind=="wolf") and u.hp<u.max_hp*b.rules.flee
    var retreat=b.preview("retreat")
    if flee and retreat.ok:return retreat
    var guard=b.preview("guard")
    var shot=b.preview("attack",target.id)
    if not flee and shot.ok:
        if human and b.preview("aim",target.id).ok and shot.chance<ai.aim_below:return b.preview("aim",target.id)
        return shot
    if not flee and b.in_range(u,u.cell,target):
        if human and guard.ok:return guard
        return b.preview("end")
    var paths=b.routes(u,u.ap)
    var best=INF
    var goal=u.cell
    for q in paths:
        var dist=b.dist(q,target.cell)
        var score=dist*ai.close+paths[q].danger*ai.danger+paths[q].cost
        if flee:score=(b.board[0].length()-q.x)*ai.escape-dist+paths[q].danger*ai.escape_danger
        elif human or spirit:
            if u.weapon in ["bow","whisper"]:score=abs(dist-ai.spacing)*ai.distance_weight+paths[q].cost+paths[q].danger*ai.avoid
            if b.in_range(u,q,target):score-=ai.sight_bonus
            if human and b.tile(q)=="c":score-=ai.cover
        elif u.kind=="wolf":
            for other in b.units.values():
                if other==u or other.kind!="wolf" or not other.alive():continue
                if Vector2(q-target.cell).dot(Vector2(other.cell-target.cell))<0:score-=ai.encircle
        if score<best:best=score;goal=q
    if goal!=u.cell:return b.preview("move",goal)
    if human and guard.ok:return guard
    return b.preview("end")
