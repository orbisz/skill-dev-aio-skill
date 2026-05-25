---
name: skill-dev-aio
description: >
  一站式Skill开发助手，覆盖Skill全生命周期管理。
  当用户需要创建、编写、开发、发布、安装、评测、测试、调试、迁移、批量管理、优化Skill时触发。
  当用户提到"创建skill"、"开发skill"、"发布skill"、"安装skill"、"评测skill"、
  "skill评测"、"skill跑分"、"skill迁移"、"跨平台skill"、"批量更新skill"、
  "skill版本管理"、"skill开发最佳实践"、"怎么写SKILL.md"、"skill结构验证"时触发。
  也适用于用户询问Skill开发流程、规范、跨平台兼容性等话题。
---

# skill-dev-aio：一站式Skill开发助手

## 概述

skill-dev-aio 是一个 meta-skill，覆盖 Skill 从创建到迭代的全生命周期。
核心理念：**把重复的任务（Task）交给 AI，把体验（Experience）和判断（Judgment）留给自己**。

### 六大功能

| 功能 | 说明 | 详细指南 |
|------|------|---------|
| 快速创建 Skill | 四步思考法引导，生成规范的 SKILL.md | `references/create-guide.md` |
| 一键发布/安装 | 多平台发布流程，各平台安装方式 | `references/publish-install-guide.md` |
| 评测与跑分 | 评测用例设计、基准生成、迭代优化 | `references/evaluation-guide.md` |
| 检查与查询 | Skill 状态检查、结构验证、批量查询 | `references/query-guide.md` |
| 跨平台迁移 | 三纯净原则、HTML 注释隔离、迁移工具 | `references/migration-guide.md` |
| 批量更新 | 版本号管理、CHANGELOG、批量操作 | `references/batch-update-guide.md` |

### 何时使用此 Skill

当用户的需求涉及 Skill 开发全流程中的任意环节时，都应使用此 Skill。特别是：

- 用户想从零开始创建一个新 Skill
- 用户有一个已有的 Skill 需要改进、发布或迁移
- 用户提到 Skill 开发中的具体痛点（触发不准、跨平台不兼容、调试效率低等）
- 用户询问 Skill 相关的最佳实践或规范

## 功能一：快速创建 Skill

引导用户通过四步思考法创建 Skill，这是最核心的功能。

### 四步思考法

**顺序很重要**——很多人一上来就写流程，结果触发不准（缺第1步）或者交付不稳（缺第2步）。务必从"触发时机"开始倒推。

1. **确定触发时机**：先想清楚"用户在什么场景会用到"，梳理关键词和上下文条件——这直接决定 `description` 怎么写
2. **确定输入与输出**：明确需要哪些参数、交付什么产物，避免流程发散
3. **确定大致流程**：用 3-7 步串起核心步骤，先骨架后细节
4. **补充细节与规则**：补全边界情况、错误处理、约束条件，准备示例

### 创建步骤

与用户对话，逐步收集以下信息：
- Skill 的核心目标是什么？
- 用户会在什么场景下使用？（列出 5-10 种说法）
- 需要哪些输入参数？产出什么输出？
- 有哪些边界情况和错误场景需要考虑？

收集完毕后，生成 SKILL.md 文件，包含：
- YAML frontmatter（`name` + `description` 为必需字段）
- 快速开始 / 使用示例
- 参数列表（表格形式）
- 工作流步骤（祈使句，解释为什么）
- 错误处理表

### 目录结构

```
my-skill/
├── SKILL.md          ← 唯一必需的文件
├── scripts/          ← 可执行脚本（可选）
├── references/       ← 参考文档（可选）
└── assets/           ← 静态资源（可选）
```

完整的创建指南请读 `references/create-guide.md`，内含详细的四步思考法自问清单、SKILL.md 模板、description 编写技巧和脚本编写建议。

## 功能二：一键发布/安装

### 发布流程

```
编写完成 → 验证结构 → 提交到 Git → 推送到远程 → 平台发布 → 审核通过 → 可安装
```

#### 发布前检查

```bash
# 结构验证
python <skill-dev-aio路径>/scripts/validate_skill.py <skill目录>

# 跨平台兼容性检查
python <skill-dev-aio路径>/scripts/check_cross_platform.py <skill目录>
```

#### 支持的发布渠道

- **Git 仓库发布**（推荐）：push 到 `main` 分支，平台自动关联
- **Zip 发布**：打包后上传到平台
- **CLI 发布**：`npx skills publish`（skills.sh）、`clawhub publish`（ClawHub）
- **Aone 平台**：创建 Skill 自动生成 Git 仓库，push 后点击发布

#### 安装方式

不同平台的 Skill 目录位置不同，安装时放在对应目录即可。详细对照表和各平台安装命令见 `references/publish-install-guide.md`。

### 验证安装

安装完成后，用以下命令确认：
```bash
python <skill-dev-aio路径>/scripts/validate_skill.py <skill目录>
```

## 功能三：评测与跑分

Skill 开发的核心瓶颈不在"写"，而在"改完之后让 Agent 看到改完的版本"。评测驱动开发（Eval-Driven Dev）通过预设回归用例来加速迭代。

### 评测流程

1. **准备测试用例**：覆盖正常场景、边界场景、变体场景
2. **运行评测**：分别跑 with-skill 和 baseline（无 skill）两组，对比结果
3. **量化评估**：设置可客观验证的断言（二元 pass/fail）
4. **生成基准报告**：聚合通过率、耗时、token 用量
5. **迭代优化**：改完重跑，通过率不达标自动阻断

### 如何使用

skill-dev-aio 委托给 skill-creator 处理评测流程。当用户要求评测时：

1. 调用 skill-creator 的相关能力
2. 用户也可以用本 skill 的脚本做快速验证

详细的评测方法论、断言设计原则、自动化门禁配置见 `references/evaluation-guide.md`。

## 功能四：检查与查询

### 查询 Skill 列表

根据用户当前的 Agent 平台，查看对应 skills 目录下的 Skill。

```bash
# 列出 skills 目录（路径因平台而异）
ls ~/.claude/skills/
```

### 验证 Skill 结构

```bash
python <skill-dev-aio路径>/scripts/validate_skill.py <skill目录>
python <skill-dev-aio路径>/scripts/validate_skill.py <skill目录> --json  # 机器可读
```

验证项：SKILL.md 存在性、YAML frontmatter 完整性、name 格式、description 长度、正文行数。

### 跨平台兼容性检查

```bash
python <skill-dev-aio路径>/scripts/check_cross_platform.py <skill目录>
```

检测三类污染：平台触发符（@, /, !）、硬编码工具名、硬编码路径。

### 查看 Skill 信息

- 版本：从 SKILL.md 的 `version` 字段提取
- 变更记录：查看 CHANGELOG.md
- Git 状态：`git -C <skill目录> log --oneline -5`

更多查询场景和批量查询命令见 `references/query-guide.md`。

## 功能五：跨平台迁移

跨平台兼容性是 Skill 生态的核心挑战。不同平台对 Skill 的解析行为有差异，但只要遵循三纯净原则，至少 80% 的内容天然可移植。

### 三纯净原则

1. **正文纯文本**：不写任何平台特定的 @、/、! 触发符。必须提及时用引号当例子讲，而不是当指令用
2. **工具用能力描述**：写"执行 shell 命令"而非"调用 Bash 工具"，写"抓取网页内容"而非"使用 WebFetch"
3. **路径不写死**：用相对路径或 `<skills目录>` 占位，不写 `~/.claude/skills/`

### HTML 注释隔离

无法避免的平台差异，用 HTML 注释包裹：

```markdown
<!-- platform: aone-copilot -->
使用 `/ticket assign` 命令分配工单。
<!-- /platform -->

<!-- platform: default -->
输出"建议指派给：<候选人>"，由用户手动操作。
<!-- /platform -->
```

### 迁移工具

```bash
# 检查跨平台问题
python <skill-dev-aio路径>/scripts/check_cross_platform.py <skill目录>

# 生成目标平台适配版本
python <skill-dev-aio路径>/scripts/migrate_platform.py <skill目录> --target cursor --output ./cursor-version/SKILL.md
```

完整的迁移方法论、各平台差异对照表、迁移 checklist 见 `references/migration-guide.md`。

### 兜底原则

把"必须确定执行"的逻辑放进 `scripts/*.py`——Python 脚本天然跨平台，只要平台支持 shell 就能跑，避免靠 LLM 在不同平台"复述"指令产生偏差。

## 功能六：批量更新

### 版本号管理

```bash
# 单 Skill 版本升级
python <skill-dev-aio路径>/scripts/bump_version.py <skill目录> patch   # 1.0.0 -> 1.0.1
python <skill-dev-aio路径>/scripts/bump_version.py <skill目录> minor   # 1.0.1 -> 1.1.0
python <skill-dev-aio路径>/scripts/bump_version.py <skill目录> major   # 1.1.0 -> 2.0.0
python <skill-dev-aio路径>/scripts/bump_version.py <skill目录> --set 2.0.0
```

### CHANGELOG 生成

```bash
python <skill-dev-aio路径>/scripts/generate_changelog.py <skill目录>
python <skill-dev-aio路径>/scripts/generate_changelog.py <skill目录> --since v1.0.0
```

### 批量操作

当管理多个 Skill 时，用循环批量执行：
```bash
# 批量验证
for d in ~/.claude/skills/*/; do
  python <skill-dev-aio路径>/scripts/validate_skill.py "$d"
done
```

完整的批量操作脚本、健康报告生成、废弃机制见 `references/batch-update-guide.md`。

## 开发最佳实践

开发 Skill 时应遵循以下核心原则。完整版见 `references/best-practices.md`。

### 写作原则

- **用祈使句**：直接告诉 Agent 该做什么。✅ `从用户输入中提取参数`，❌ `Agent 应该从用户输入中提取参数`
- **解释为什么**：让 Agent 理解意图后自主决策。✅ `使用 headed 模式，因为目标网站会检测 headless 环境`

### description 是触发的关键

Agent 倾向于"少触发"而非"多触发"，所以 description 要写得"积极"：
- 列举 5-10 个触发关键词
- 包含具体使用场景
- 保持平台中性（不出现平台名）

### 脚本编写建议

- **零依赖优先**：尽量使用语言标准库
- **结构化输出**：输出 JSON 到 stdout，方便解析
- **明确退出码**：成功 0，失败非 0

### 跨平台兼容性速查

快速记忆口诀，详情见 `references/platform-compat.md`：

```
三纯净：正文不用 @/!，工具不说名称，路径不写死
隔离：有差异 → HTML注释，没兜底 → default区块，确定性 → 脚本下沉
```

## 自我进化机制

此 Skill 本身也遵循自我进化原则。

每次执行完本 Skill 后：
1. 评估输出是否达成目标（pass / fail）
2. 失败时反思原因，在对话中记录"失败案例 + 改进建议"
3. 同一条改进建议在多次使用中被反复提及时，提炼为正式规则更新本 SKILL.md

如果用户提供了明确的反馈或纠正，直接在本次对话中更新相应的 reference 文件或本文件。

## 脚本速查

所有脚本位于 `scripts/` 目录下：

| 脚本 | 用途 | 用法 |
|------|------|------|
| `validate_skill.py` | 验证 Skill 结构完整性 | `python validate_skill.py <目录>` |
| `bump_version.py` | 升级版本号 | `python bump_version.py <目录> [major\|minor\|patch]` |
| `check_cross_platform.py` | 检查跨平台兼容性 | `python check_cross_platform.py <目录>` |
| `generate_changelog.py` | 生成 CHANGELOG | `python generate_changelog.py <目录>` |
| `migrate_platform.py` | 迁移到目标平台 | `python migrate_platform.py <目录> --target <平台>` |

脚本设计遵循零依赖原则，仅使用 Python 标准库。

## 自我进化机制
每次执行完本 Skill 后：
1. 评估输出是否达成目标（pass / fail）
2. fail 时反思失败原因，在 diary/YYYY-MM-DD.md 追加「失败案例 + 修复建议」
3. 某条修复建议在最近 3 次执行中被反复提及时，提炼为正式规则，提交 PR 修改本 SKILL.md

## 参考资源

- `references/create-guide.md` — 快速创建 Skill 详细指南（四步思考法、模板、description 技巧）
- `references/publish-install-guide.md` — 发布安装详细指南（多渠道发布、各平台安装方式）
- `references/evaluation-guide.md` — 评测跑分详细指南（用例设计、基准生成、自动化门禁）
- `references/query-guide.md` — 检查查询详细指南（状态检查、批量查询命令）
- `references/migration-guide.md` — 跨平台迁移详细指南（三纯净原则、HTML 隔离、迁移步骤）
- `references/batch-update-guide.md` — 批量更新详细指南（版本管理、CHANGELOG、批量操作）
- `references/best-practices.md` — 开发最佳实践（写作原则、反模式避免、质量门禁）
- `references/platform-compat.md` — 跨平台兼容性速查表（工具名映射、路径约定、快速参考卡片）
