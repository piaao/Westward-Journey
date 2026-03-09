# 《西游行》Steam 版 — 项目仓库

2D 俯视角动作 RPG，剧情模式 + 联网护送模式，Godot 4.x 开发，目标平台 Steam。

## 仓库结构

```
steam游戏-西游行/
├── README.md                    # 本文件
├── .gitignore                   # 根目录 Git 忽略规则
├── 策划/                        # 策划文档
│   ├── Steam主策划案.md
│   ├── 关卡场景设计-Steam版.md
│   ├── 数值设计-Steam版.md
│   └── 文案设计-Steam版.md
├── 设计/                        # 设计文档与规范
│   ├── 西游行设计规范指南.md
│   ├── 西游行游戏架构设计.md
│   └── 立项验证-*（样片 Brief、目录说明等）
├── 项目排期/
│   └── 项目迭代排期与分工.md
├── 玩家测评/                    # 评测与反馈
├── AI独立开发Steam游戏-从0到1完全指南.md
└── 西游行/                      # Godot 4.x 2D 工程
    ├── project.godot            # 480×270 内部分辨率、输入映射
    ├── scenes/main/main_menu.tscn
    ├── scripts/main/main_menu.gd
    ├── assets/
    │   ├── characters/heroes/   # 英雄精灵（含 wukong 样片）
    │   ├── tilesets/ch1_changan/# 第一章场景样片
    │   ├── ui/ fonts/ audio/
    └── resources/               # Resource 配置
```

## 快速开始

1. 用 Godot 4.x 打开 `西游行/project.godot`。
2. 开发与排期以 **项目迭代排期与分工.md** 为准，依据主策划案与三份设计文档。

## 版本与里程碑

- **v1.0 MVP**：剧情前三章、联网 1～4 人护送、升仙系统、西游宝典等（详见主策划案 §二十）。
- 开发周期约 6 个月，阶段一～五见《项目迭代排期与分工》。

## 文档版本

| 文档 | 版本 |
|------|------|
| Steam主策划案 | v1.3 |
| 文案设计-Steam版 | v1.1 |
| 数值设计-Steam版 | v1.0 |
| 关卡场景设计-Steam版 | v1.0 |
| 项目迭代排期与分工 | v1.0 |
