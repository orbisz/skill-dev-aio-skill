# 跨平台兼容性速查表

## Agent Skills v0.1 规范

Anthropic 已于 2025-12 将 SKILL.md 格式开源为 Agent Skills v0.1 标准，目前 16+ 平台已对齐：

- Claude Code、Cursor、Codex、Gemini CLI
- Copilot、Aone Skills、AccioWork
- 更多平台持续加入中

**优先遵循该标准，是降低跨平台成本的最佳起点。**

---

## 各平台工具名映射

| 能力 | Claude Code | Codex | Cursor | Aone Copilot | 通用描述 |
|------|------------|-------|--------|-------------|---------|
| 执行命令 | Bash | Shell | Terminal | Bash | 执行 shell 命令 |
| 读取文件 | Read | Read | Read | Read | 读取文件内容 |
| 编辑文件 | Edit | Edit | Edit | Edit | 编辑文件 |
| 搜索文件 | Glob | Glob | Search | Glob | 搜索文件 |
| 搜索内容 | Grep | Grep | Grep | Grep | 搜索文件内容 |
| 网页抓取 | WebFetch | WebFetch | WebFetch | WebFetch | 抓取网页内容 |
| 写入文件 | Write | Write | Write | Write | 写入文件 |

**建议**：在 SKILL.md 中使用"通用描述"列的表达方式，让各平台自行映射。

---

## 平台特定触发符

| 平台 | 触发符 | 示例 |
|------|--------|------|
| Claude Code | `/` 斜杠命令 | `/skill-creator` |
| Aone Copilot | `/` 斜杠命令、自然语言 | `/ticket assign` |
| AccioWork | `@` 提及 | `@团队成员` |
| Slack 集成 | `@` 提及 + 自然语言 | `@bot 帮我...` |

**建议**：SKILL.md 正文不使用任何平台触发符。如需使用，用 HTML 注释隔离。

---

## Skill 目录位置对照

| 平台 | 默认 Skill 目录 | 备注 |
|------|----------------|------|
| Claude Code | `~/.claude/skills/` | 也支持项目级 `.claude/skills/` |
| Aone Copilot | `~/.aone_copilot/skills/` | 支持从 Market 一键安装 |
| QCoder | `.skills/`（项目级） | 随项目仓库管理 |
| Codex | `~/.codex/skills/` | - |
| Cursor | `~/.cursor/skills/` | - |
| AccioWork | 平台内置 + 上传安装 | 无本地目录概念 |
| 通用 | `~/.agents/skills/` | 建议的通用约定 |

---

## 路径写法对照

| 写法 | 评价 |
|------|------|
| `~/.claude/skills/my-skill/` | ❌ 绑定 Claude Code |
| `~/.aone_copilot/skills/my-skill/` | ❌ 绑定 Aone Copilot |
| `~/.agents/skills/my-skill/` | ⚠️ 较好但仍假定目录结构 |
| `<skills目录>/my-skill/` | ✅ 通用占位符 |
| `scripts/helper.py` | ✅ 相对路径 |
| `$SKILL_DIR/scripts/helper.py` | ✅ 变量引用 |

---

## 发布/安装工具对照

| 平台 | 安装工具 |
|------|---------|
| skills.sh | `npx skills install <name>` |
| ClawHub | `clawhub install <name>` |
| Aone Skills | `aone-kit skill install <name>` 或 UI 安装 |
| Claude Code | 手动放入 `~/.claude/skills/` |
| 通用 | unzip + 放入对应目录 |

---

## 兼容性检查清单

使用以下命令检查跨平台兼容性：

```bash
python scripts/check_cross_platform.py <skill目录>
```

检查项对应三纯净原则：

| 原则 | 检查内容 | 违规标识 |
|------|---------|---------|
| 正文纯文本 | 平台触发符 (@, /, !) | `[平台触发符]` |
| 工具用能力描述 | 硬编码工具名 | `[工具名]` |
| 路径不写死 | 硬编码平台路径 | `[路径]` |
| description 中性化 | 提到具体平台名 | `[description]` |

---

## 快速参考卡片

```
三纯净口诀：
  正文不用 @ / !
  工具不说 Bash / Read
  路径不写 ~/.claude

隔离口诀：
  有差异 → HTML注释
  没兜底 → default区块
  确定性 → 脚本下沉

检查口诀：
  创建后 → validate
  发布前 → check_cross_platform
  迁移时 → migrate_platform
```
