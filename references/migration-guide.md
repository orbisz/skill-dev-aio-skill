# 跨平台迁移详细指南

## 核心理念：三纯净原则

Skill 跨平台迁移的核心挑战来自三种"污染"。以下是每种污染的识别和清理方法。

---

## 污染类型一：平台语法污染

**定义**：SKILL.md 中使用了特定平台的触发符或命令语法。

| 平台 | 污染示例 | 问题 |
|------|---------|------|
| AccioWork | `@团队成员` | 其他平台不识别的 @ 语法 |
| Aone Copilot | `/cmd` | 其他平台不识别的 / 命令 |
| Claude Code | `!bash` | 其他平台不识别的 ! 语法 |

**应对：正文纯文本**
- 不写任何平台特定的 @、/、! 触发符
- 必须提及时用引号当例子讲，而不是当指令用
- 用 "当任务需要分配时，输出建议指派人" 代替 "@团队成员 分配"

---

## 污染类型二：工具命名污染

**定义**：SKILL.md 中硬编码了特定平台的工具名称。

| 功能 | Claude Code | Codex | Cursor |
|------|------------|-------|--------|
| 执行命令 | Bash | Shell | Terminal |
| 读取文件 | Read | Read | Read |
| 编辑文件 | Edit | Edit | Edit |
| 搜索文件 | Glob | Glob | Search |
| 搜索内容 | Grep | Grep | Grep |

**应对：工具用能力描述**
- 不写"调用 Bash 工具"，写"执行 shell 命令"
- 不写"使用 WebFetch"，写"抓取网页内容"
- 不写"使用 Read 读取文件"，写"读取文件内容"

---

## 污染类型三：路径环境污染

**定义**：SKILL.md 中硬编码了特定平台的路径。

| 平台 | 典型路径 |
|------|---------|
| Claude Code | `~/.claude/skills/` |
| Aone Copilot | `~/.aone_copilot/skills/` |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |

**应对：路径不写死**
- 用相对路径代替绝对路径
- 用 `~/.agents/skills/` 或 `<skills目录>` 作为通用占位符
- 将路径相关逻辑封装到脚本中，通过参数传入

---

## HTML 注释隔离

对于无法避免的平台差异，使用 HTML 注释进行隔离：

```markdown
<!-- platform: accio-work -->
当任务需要团队协作时，使用 `@团队成员` 触发分配。
<!-- /platform -->

<!-- platform: aone-copilot -->
当任务需要工单流转时，使用 `/ticket assign` 命令。
<!-- /platform -->

<!-- platform: default -->
当任务需要分配时，输出"建议指派给：<候选人>"，由用户手动操作。
<!-- /platform -->
```

**规则：**
- `<!-- platform: xxx -->` 指定目标平台
- `<!-- /platform -->` 结束平台特定区块
- `default` 区块作为兜底，所有平台都渲染
- 不支持的平台自动忽略非 default 区块

---

## 迁移实施步骤

### Step 1：跑兼容性检查

```bash
python scripts/check_cross_platform.py <skill目录>
```

查看违规清单，了解需要清理哪些问题。

### Step 2：逐项清理

按优先级清理：
1. **路径污染**（最影响可移植性）
2. **工具名污染**（影响跨平台执行）
3. **平台语法污染**（影响跨平台解析）
4. **description 中性化**（影响跨平台触发）

### Step 3：添加 HTML 注释隔离

对无法避免的平台差异，用 HTML 注释包裹。

### Step 4：验证迁移结果

```bash
# 生成目标平台的版本
python scripts/migrate_platform.py <skill目录> --target cursor --output ./cursor-version/SKILL.md

# 再次检查兼容性
python scripts/check_cross_platform.py <skill目录>

# 在目标平台测试
```

### Step 5：跨平台冒烟测试

至少在 2 个目标平台上各跑一遍，确认输出一致。

---

## 兜底原则：确定性逻辑下沉到 scripts/

把"必须确定执行"的逻辑放进 `scripts/*.py`。

**为什么：**
- Python 脚本天然跨平台
- 只要平台支持执行 shell 命令就能跑
- 避免靠 LLM 在不同平台"复述"指令产生偏差

**示例：**
- 签名计算 → `scripts/sign.py`
- 数据格式转换 → `scripts/convert.py`
- 复杂验证逻辑 → `scripts/validate.py`

---

## 迁移 checklist

| 检查项 | 通过标准 |
|--------|---------|
| 跨平台冒烟 | 至少在 2 个目标平台跑一遍，输出一致 |
| 降级路径 | 每段平台特定能力都有"另一平台没有时怎么办"的兜底 |
| description 中性化 | description 不出现具体平台名（除非 Skill 本就只服务某一平台） |
| 工具名中性化 | 使用能力描述而非工具名 |
| 路径中性化 | 无硬编码的平台特定路径 |
| 触发符中性化 | 无硬编码的平台特定触发符 |

---

## 跨平台开发工作流建议

1. **以 Agent Skills v0.1 规范为基础**：该规范已被 16+ 平台支持
2. **开发时使用通用写法**：不预设特定平台
3. **发布时按需适配**：用 `migrate_platform.py` 生成平台特定版本
4. **维护单一源文件**：通过 HTML 注释隔离保留所有平台的适配内容
