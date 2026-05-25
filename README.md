# skill-dev-aio：一站式 Skill 开发助手

> 把重复的任务（Task）交给 AI，把体验（Experience）和判断（Judgment）留给自己。

## 简介

**skill-dev-aio** 是一个 meta-skill，覆盖 **Skill 全生命周期管理**——从创建到迭代，一站式搞定。

当你需要对 AI Agent 的 Skill 做以下任何操作时，它都能帮你：

| 功能 | 说明 |
|------|------|
| **快速创建** | 四步思考法引导，生成规范的 `SKILL.md` 和目录结构 |
| **一键发布/安装** | 多平台发布流程，覆盖主流 AI 工具的安装方式 |
| **评测与跑分** | 二元评估、基准生成、回归保护，避免 Skill 越改越差 |
| **检查与查询** | Skill 状态检查、结构验证、跨平台兼容性诊断、批量查询 |
| **跨平台迁移** | 三纯净原则 + HTML 注释隔离，一份代码适配多个平台 |
| **批量更新** | 版本号管理、CHANGELOG 自动生成、批量升级脚本 |

### 适用场景

- "帮我创建一个发送钉钉通知的 Skill"
- "这个 Skill 的 description 触发不准，帮我优化"
- "帮我检查这个 Skill 在 Cursor 上能不能用"
- "把 Skill 发布到 Aone 平台"
- "给我的所有 Skill 批量升级版本号"
- "帮我设计评测用例，验证这个 Skill 好不好用"

### 内置工具脚本

| 脚本 | 用途 |
|------|------|
| `validate_skill.py` | 验证 Skill 结构完整性 |
| `bump_version.py` | 版本号升级（major/minor/patch） |
| `check_cross_platform.py` | 三纯净原则兼容性检查 |
| `generate_changelog.py` | 从 git log 生成 CHANGELOG |
| `migrate_platform.py` | 跨平台格式转换 |

---

## 安装方式

skill-dev-aio 以目录形式分发，放入对应 AI 工具的 skills 目录即可生效。

### Claude Code

```bash
# 方式一：直接克隆到 skills 目录
git clone https://github.com/your-org/skill-dev-aio.git ~/.claude/skills/skill-dev-aio

# 方式二：手动下载解压
# 将 skill-dev-aio 目录放入 ~/.claude/skills/
cp -r skill-dev-aio ~/.claude/skills/

# 方式三：符号链接（推荐开发时使用）
ln -s $(pwd)/skill-dev-aio ~/.claude/skills/skill-dev-aio

# 验证安装
ls ~/.claude/skills/skill-dev-aio/SKILL.md
```

安装完成后，在 Claude Code 中输入 `/skill-dev-aio` 或直接说"帮我创建一个 Skill"即可触发。

### Codex (OpenAI)

```bash
# 克隆到 Codex skills 目录
git clone https://github.com/your-org/skill-dev-aio.git ~/.codex/skills/skill-dev-aio

# 或手动放入
cp -r skill-dev-aio ~/.codex/skills/

# 验证
ls ~/.codex/skills/skill-dev-aio/SKILL.md
```

> **注意**：Codex 的工具名与 Claude Code 不同（如 Shell 代替 Bash），skill-dev-aio 自身遵循三纯净原则，使用通用能力描述，无需额外适配。

### OpenCode

```bash
# OpenCode 使用 ~/.opencode/skills/ 目录
git clone https://github.com/your-org/skill-dev-aio.git ~/.opencode/skills/skill-dev-aio

# 或手动放入
cp -r skill-dev-aio ~/.opencode/skills/

# 验证
ls ~/.opencode/skills/skill-dev-aio/SKILL.md
```

### Cursor

```bash
# Cursor skills 目录
cp -r skill-dev-aio ~/.cursor/skills/

# 验证
ls ~/.cursor/skills/skill-dev-aio/SKILL.md
```

### Aone Copilot（阿里内部）

```bash
# 方式一：使用 aone-kit CLI（推荐）
aone-kit skill install skill-dev-aio

# 方式二：从 Aone Skill Market 一键安装（通过 UI 操作）

# 方式三：手动安装
unzip skill-dev-aio.zip -d ~/.aone_copilot/skills/

# 方式四：符号链接
ln -s $(pwd)/skill-dev-aio ~/.aone_copilot/skills/skill-dev-aio
```

### Gemini CLI

```bash
cp -r skill-dev-aio ~/.gemini/skills/

# 验证
ls ~/.gemini/skills/skill-dev-aio/SKILL.md
```

### 通用安装（其他 AI 工具）

大多数 AI 工具的 skills 目录约定为 `~/.agents/skills/`，如果不确定，可以试试：

```bash
cp -r skill-dev-aio ~/.agents/skills/
```

各平台 Skill 目录速查：

| 平台 | Skill 目录 |
|------|-----------|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.codex/skills/` |
| OpenCode | `~/.opencode/skills/` |
| Cursor | `~/.cursor/skills/` |
| Aone Copilot | `~/.aone_copilot/skills/` |
| Gemini CLI | `~/.gemini/skills/` |
| QCoder | `.skills/`（项目级） |
| 通用约定 | `~/.agents/skills/` |

---

## 快速验证

安装后运行以下命令确认 Skill 正常工作：

```bash
# 结构验证
python ~/.claude/skills/skill-dev-aio/scripts/validate_skill.py ~/.claude/skills/skill-dev-aio

# 跨平台兼容性检查
python ~/.claude/skills/skill-dev-aio/scripts/check_cross_platform.py ~/.claude/skills/skill-dev-aio
```

看到 `✅ 验证通过！` 即表示安装成功。

---

## 目录结构

```
skill-dev-aio/
├── SKILL.md                    # 核心指令文件（唯一必需文件）
├── references/                 # 详细参考指南（按需加载）
│   ├── create-guide.md         # 快速创建 Skill
│   ├── publish-install-guide.md # 发布与安装
│   ├── evaluation-guide.md     # 评测与跑分
│   ├── query-guide.md          # 检查与查询
│   ├── migration-guide.md      # 跨平台迁移（三纯净原则）
│   ├── batch-update-guide.md   # 批量更新
│   ├── best-practices.md       # 开发最佳实践
│   └── platform-compat.md      # 平台兼容性速查表
└── scripts/                    # 可执行脚本（零依赖，纯标准库）
    ├── validate_skill.py
    ├── bump_version.py
    ├── check_cross_platform.py
    ├── generate_changelog.py
    └── migrate_platform.py
```

---

## 设计原则

skill-dev-aio 自身遵循以下原则，也是它教给用户的：

- **三纯净**：正文不用 `@` `/` `!`，工具说能力不说名称，路径不写死
- **渐进式披露**：SKILL.md 始终在上下文，references 按需加载
- **脚本下沉**：确定性逻辑交给 Python 脚本，AI 做定性判断
- **自我进化**：每次执行后评估 → 失败则反思 → 反复出现则回写到文件

---

## 常见问题

**Q: 安装后 Agent 不触发这个 Skill？**

A: 尝试明确说出触发关键词，如"帮我创建一个 Skill"、"帮我检查 Skill 的跨平台兼容性"。如果仍不触发，检查 SKILL.md 是否在正确的 skills 目录下。

**Q: 可以在多平台同时使用吗？**

A: 可以。skill-dev-aio 遵循 Agent Skills v0.1 规范，使用通用能力描述，一份代码可在 16+ 平台上运行。如需平台特定适配，用 HTML 注释隔离即可。

**Q: 如何更新到最新版本？**

A: 如果通过 git clone 安装，`git pull` 即可。如果手动安装，重新下载覆盖原目录。

---

## License

MIT
