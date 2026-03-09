extends Control
## 主菜单脚本
## 阶段一：占位实现，阶段二起接入实际场景切换

func _ready() -> void:
	_connect_buttons()

func _connect_buttons() -> void:
	var story := $MarginContainer/VBoxContainer/StoryMode as Button
	var network := $MarginContainer/VBoxContainer/NetworkMode as Button
	var trial := $MarginContainer/VBoxContainer/TrialMode as Button
	var compendium := $MarginContainer/VBoxContainer/Compendium as Button
	var settings := $MarginContainer/VBoxContainer/Settings as Button
	var exit := $MarginContainer/VBoxContainer/Exit as Button

	if story:
		story.pressed.connect(_on_story_mode_pressed)
	if network:
		network.pressed.connect(_on_network_mode_pressed)
	if trial:
		trial.pressed.connect(_on_trial_mode_pressed)
	if compendium:
		compendium.pressed.connect(_on_compendium_pressed)
	if settings:
		settings.pressed.connect(_on_settings_pressed)
	if exit:
		exit.pressed.connect(_on_exit_pressed)

func _on_story_mode_pressed() -> void:
	# 阶段二：加载剧情模式入口
	print("[MainMenu] 剧情模式（阶段二实现）")

func _on_network_mode_pressed() -> void:
	# 阶段二：加载联网大厅
	print("[MainMenu] 联网模式（阶段二实现）")

func _on_trial_mode_pressed() -> void:
	# 阶段三：漫游体验
	print("[MainMenu] 漫游体验（阶段三实现）")

func _on_compendium_pressed() -> void:
	# 阶段三：西游宝典
	print("[MainMenu] 西游宝典（阶段三实现）")

func _on_settings_pressed() -> void:
	# 阶段二：设置界面
	print("[MainMenu] 设置（阶段二实现）")

func _on_exit_pressed() -> void:
	get_tree().quit()
