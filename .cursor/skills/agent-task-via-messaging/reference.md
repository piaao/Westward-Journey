# 消息协议与接入参考

**配置约定**：发消息前必须先读取项目内 **`.cursor/config/QQ机器人配置.txt`**（或当前通道对应配置）；若文件不存在或缺少必填项，不发送消息并提示用户。

## 一、数据结构示例

### Task（任务）

```json
{
  "id": "task-uuid-001",
  "agent": "explore",
  "prompt": "在 src/ 下查找所有 API 路由",
  "priority": "normal",
  "deadline": "2025-03-07T18:00:00Z",
  "created_at": "2025-03-06T10:00:00Z",
  "status": "running",
  "result_summary": null
}
```

`status` 建议：`pending` | `running` | `done` | `failed` | `cancelled`

### AgentStatus（代理状态）

```json
{
  "agent": "explore",
  "current_task_id": "task-uuid-001",
  "current_prompt_preview": "在 src/ 下查找所有 API 路由",
  "updated_at": "2025-03-06T10:05:00Z",
  "last_result_summary": "找到 12 个路由，已写入 report.md"
}
```

### DailySummary（每日汇总）

```json
{
  "date": "2025-03-06",
  "agents": [
    {
      "agent": "explore",
      "completed_count": 3,
      "completed_tasks": [
        { "id": "task-001", "prompt_preview": "查找 API 路由", "result": "已写入 report.md" }
      ],
      "errors_or_issues": []
    }
  ]
}
```

## 二、消息解析规则（建议）

- **分配任务**：匹配 `任务\s+@?(\S+)\s+(.+)` 或 `assign\s+(\S+)\s+(.+)`，第一组为代理名，第二组为任务描述。可从描述中解析 `优先级:高`、`截止:2025-03-07`。
- **查看状态**：匹配 `状态\s*(\S*)` 或 `status\s*(\S*)`，空则查全部，否则查指定代理。
- **每日汇总**：匹配 `今日汇总|日报|daily`，日期默认当天，可扩展为 `日报 2025-03-05` 查历史。

## 三、存储建议

- **任务与状态**：SQLite / JSON 文件 / 项目内 `.cursor/agent-tasks/` 目录，按需选其一。
- **汇总**：按日期存一份 DailySummary（如 `summaries/2025-03-06.json`），便于历史查询与推送。

## 四、企业微信接入要点

- **收消息**：自建服务接收「接收消息」回调，解析 `Content` 文本，按上面规则转为「分配/状态/汇总」并执行，将回复通过「发送消息到群/人」API 或应用消息回发。
- **发通知**：使用「应用消息」或「群机器人 webhook」推送状态变更、每日汇总。
- 文档：<https://developer.work.weixin.qq.com/document/>（接收消息、发送消息、应用消息）。

## 五、QQ / 微信 机器人

### QQ 配置文件路径（本技能统一）

- 路径：**`.cursor/config/QQ机器人配置.txt`**（该目录已加入 `.gitignore`，不会提交）。
- 发消息前必须先读取此文件，解析出所需字段；若不存在或缺少必填项，提示「请将 QQ 机器人配置放入 .cursor/config/QQ机器人配置.txt 并填全必填项」，不发送。

### 个人机器人（本机协议端，如 go-cqhttp / NapCat / Lagrange）

配置文件示例（`.cursor/config/QQ机器人配置.txt`）：

```
QQ机器人（个人）
API 地址：http://127.0.0.1:5700
Token：（若在端侧开启了鉴权则填写，否则留空）
群号：（要接收命令/发送状态与日报的群号）
```

- **必填**：API 地址。Token 按端侧是否开启鉴权填写；群号在需要发到群时必填。
- 实现时用 API 地址 + Token 调 OneBot 接口（如发送群消息），命令格式见「二、消息解析规则」。

### QQ 开放平台（App ID / App Secret）

若使用 QQ 开放平台，同一路径下可配置为：

```
QQ机器人
App ID：xxx
App Secret：xxx
频道ID：xxx          # 发到频道时填（子频道 ID）
私信GuildID：xxx     # 发给自己 QQ（私信）时填，从私信事件或创建私信会话得到
# 或首次发私信时填：我的用户ID + 源频道ID（须与机器人在同一频道内）
```

- **必填**：App ID、App Secret。发消息时先据此获取 access_token，再调用开放平台发送接口；若需收消息，另需在开放平台配置回调或订阅。

- **QQ**：可参考 QQ 机器人框架（如基于 OneBot 的实现）接收群/私聊消息，同样用上述命令格式解析。
- **个人微信**：多依赖第三方协议或公众号/小程序；若仅需「发日报」，可先用企业微信或邮件推送，逻辑复用。

## 六、QQ 收发消息脚本（已实现）

项目内已提供脚本，**先读 `.cursor/config/QQ机器人配置.txt` 再发/收**：

- **发消息**：`python .cursor/skills/agent-task-via-messaging/scripts/qq_bot.py send "要发的内容"`  
  - 发到**频道**：需在配置中填写 **频道ID**（或环境变量 `QQ_CHANNEL_ID`、或参数 `--channel`）。  
  - **发给自己 QQ（私信）**：在配置中填写 **私信GuildID**（从私信事件或创建私信会话得到），或填写 **我的用户ID** + **源频道ID**（你与机器人须在同一频道内）；命令行加 `--dm` 即走私信：`python .../qq_bot.py send "内容" --dm`。
- **收消息**：`python .cursor/skills/agent-task-via-messaging/scripts/qq_bot.py receive [--port 8787]`  
  - 启动 HTTP 回调服务，用于接收 QQ 开放平台推送的事件；需在开放平台将回调 URL 配置为该服务的外网地址。

配置中需包含：`App ID`、`App Secret`；发频道消息还需 `频道ID`。

## 七、最小实现清单

1. 定义 Task / AgentStatus / DailySummary 的读写接口（内存或文件）。
2. 实现三条逻辑：创建任务并关联代理、按代理/全部查询状态、按日聚合生成 DailySummary。
3. 文本解析层：从用户输入字符串解析出「分配/状态/汇总」及参数。
4. 接入层：将解析结果调用上述逻辑，把返回内容格式化为消息文本或 Markdown，再对接企业微信/QQ 的发送 API 或本地输出。
