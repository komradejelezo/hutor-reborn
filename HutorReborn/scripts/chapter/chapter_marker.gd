extends HutorInteractable
@export var chapter_action:=""
func interaction_priority() -> int:return 3 if chapter_action.begins_with("home_") else 11
func prompt_text() -> String:return "E — "+title
func interact() -> Dictionary:return {"chapter_action":chapter_action}
