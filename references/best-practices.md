# Skill 开发最佳实践

本文档汇集 Skill 开发中的关键原则和常见陷阱，基于社区实践和文章《重新定义Skill开发》总结。

---

## 写作原则

### 用祈使句

直接告诉 Agent 该做什么，而不是描述性地说明。

- ✅ `从用户输入中提取 webhook_url 参数`
- ❌ `Agent 应该从用户输入中提取参数`

### 解释「为什么」

与其堆砌 MUST / SHOULD，不如解释原因，让 Agent 理解意图后自主决策。

- ✅ `使用 --headed 模式打开浏览器，因为会议室平台会检测 headless 环境并拒绝访问`
- ❌ `必须使用 --headed 模式`

当 Agent 理解了原因的真正重要性时，它在边缘情况下的表现会更好。

### 控制篇幅

- SKILL.md 正文建议控制在 **500 行以内**
- 超出时，将详细内容拆分到 `references/` 目录
- 在正文中用明确的指针告知何时读取哪个 reference 文件

### 保持通用性

Skill 应该是通用的，不要过度绑定到特定的示例。用理论指导代替硬编码的特例。

- ✅ `从用户输入中提取目标 URL 参数`
- ❌ `从用户输入中提取 https://example.com/api/v1 作为目标 URL`

---

## description 编写技巧

`description` 是 Skill 被触发的唯一入口。由于 Agent 倾向于"少触发"而非"多触发"，description 需要写得"积极"一些。

### 关键要点

1. **列举触发关键词**：覆盖用户可能用的多种说法
2. **包含具体场景**：描述什么情况下应该使用这个 Skill
3. **区分相邻 Skill**：如果存在功能相近的 Skill，说明如何区分
4. **保持中性**：不出现具体平台名（除非 Skill 本就只服务某一平台）

### 示例对比

| 写法 | 评价 |
|------|------|
| `帮助用户处理工单` | 太笼统，触发率低 |
| `工单批量预处理技能。当用户提到"处理所有工单"、"排查所有工单"、"批量处理工单"、"我的工单有多少"、"帮我看看工单"时，立即触发此技能。` | 关键词丰富，场景明确，触发率高 |

### description 长度

- 最少：20 字符（极其简单明确的 Skill）
- 推荐：100-300 字符（大多数 Skill）
- 最大：1024 字符（Agent Skills 规范硬限制）

---

## 资源组织模式

### 按变体组织

当 Skill 需要支持多个变体（如不同框架、不同平台）时，推荐按变体组织 references：

```
cloud-deploy/
├── SKILL.md           ← 通用工作流 + 变体选择逻辑
└── references/
    ├── aliyun.md      ← 阿里云部署指南
    ├── aws.md         ← AWS 部署指南
    └── azure.md       ← Azure 部署指南
```

Agent 会根据用户的实际需求，只读取相关的 reference 文件。

### 按复杂度分层

```
complex-skill/
├── SKILL.md           ← 核心工作流，始终加载
├── references/
│   ├── quick-start.md ← 快速上手，首次使用时加载
│   ├── advanced.md    ← 高级用法，遇到特定需求时加载
│   └── troubleshooting.md ← 排错指南，出错时加载
└── scripts/
    └── helper.py      ← 确定性辅助脚本
```

---

## 脚本编写原则

### 零依赖优先

脚本尽量使用语言标准库，避免需要额外安装依赖。

- ✅ `import json, sys, os, re`（Python 标准库）
- ❌ `import requests, pandas, numpy`（需要 pip install）

如果确实需要第三方库，在 SKILL.md 中明确说明如何安装。

### 多语言 fallback

提供 Python → Node.js → Shell 的降级方案：

```markdown
执行脚本发送消息：
1. 优先：`python3 scripts/send.py --url URL --msg "消息"`
2. Python 不可用时：`node scripts/send.js --url URL --msg "消息"`
3. Node.js 也不可用时：`curl -X POST URL -d '{"msg": "消息"}'`
```

### 结构化输出

脚本输出 JSON 到 stdout，方便 Agent 解析结果：

```python
result = {"success": True, "data": {...}}
print(json.dumps(result))
sys.exit(0 if result["success"] else 1)
```

### 明确退出码

- `0`：成功
- `1`：一般错误
- `2`：参数错误
- 让 Agent 能根据退出码判断执行结果

---

## 避免的反模式

### 反模式一：硬编码示例数据

```markdown
❌ `发送消息到 webhook_url=https://hooks.example.com/xxx`
✅ `发送消息到用户提供的 webhook_url`
```

### 反模式二：过度约束

```markdown
❌ `必须按 step 1→2→3→4→5→6→7 顺序执行，不可跳过`
✅ `核心步骤（1-3）按顺序执行，后续步骤可根据实际情况调整顺序`
```

### 反模式三：平台假定

```markdown
❌ `调用 Bash 工具执行 npm install`
✅ `执行 npm install 安装依赖`
```

### 反模式四：忽略错误场景

```markdown
❌ `发送请求后检查响应`
✅ `发送请求后检查响应：
  - 状态码 200：解析返回数据
  - 状态码 401：提示用户检查认证信息
  - 状态码 5xx：提示服务端异常，建议稍后重试
  - 网络错误：提示网络连接异常`
```

---

## 质量门禁 checklist

在 Skill 发布前确保：

| 检查项 | 通过标准 |
|--------|---------|
| 结构完整 | `validate_skill.py` 通过 |
| 跨平台兼容 | `check_cross_platform.py` 通过（或违规项已用 HTML 注释隔离） |
| description 质量 | 包含至少 3 个触发关键词，长度 50-1024 字符 |
| 正文行数 | ≤ 500 行（超出部分在 references/ 中） |
| 有示例 | 至少 1 个典型用户输入示例 |
| 有错误处理 | 至少覆盖 2 种常见错误场景 |
| 版本号 | 已设置 `metadata.version` 或顶层 `version` |
