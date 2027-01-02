extends "res://scripts/combat/combat_unit.gd"
var cell:Vector2i
var weapon:String
var ap:=0
var states:Dictionary={}
var locks:Dictionary={}
var fled:=false
var waited:=false
var used_step:=false
var morale:=true
func alive() -> bool:return hp>0 and not fled
