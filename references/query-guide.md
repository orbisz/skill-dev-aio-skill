# Skill 检查与查询详细指南

## 功能概述

提供 Skill 的状态检查、列表查询、结构验证等日常管理能力。

---

## 查询已安装的 Skill

### 通用方法

```bash
# 列出 skills 目录下的所有 Skill
ls ~/.claude/skills/
ls ~/.aone_copilot/skills/
ls .skills/
```

### Claude Code

在 Claude Code 中，可通过对话查询已安装的 Skill：
- "我安装了哪些 Skill？"
- "列出所有可用的 Skill"

### Aone Copilot

```bash
# 使用 aone-kit CLI
aone-kit skill list

# 或在 Aone Copilot UI 中查看 Skill 模块
```

### skills.sh

```bash
# 搜索已发布的 Skill
npx skills find <关键词>

# 查看排行榜
npx skills top
```

---

## 验证 Skill 结构完整性

```bash
# 基本验证
python scripts/validate_skill.py <skill目录>

# JSON 格式输出（用于自动化）
python scripts/validate_skill.py <skill目录> --json
```

验证项包括：
- SKILL.md 文件是否存在
- YAML frontmatter 是否完整
- `name` 字段格式是否正确（kebab-case，≤64 字符）
- `description` 字段长度是否合理（≤1024 字符）
- 正文行数是否在建议范围内（≤500 行）

---

## 检查跨平台兼容性

```bash
# 跨平台检查
python scripts/check_cross_platform.py <skill目录>

# JSON 格式输出
python scripts/check_cross_platform.py <skill目录> --json
```

检查项包括：
- **平台触发符污染**：是否包含 @、/、! 等平台特定触发符号
- **工具名污染**：是否硬编码了特定平台的工具名称
- **路径污染**：是否硬编码了特定平台的路径
- **description 中性化**：description 是否提到了具体平台名

---

## 查看 Skill 信息

### 查看基本信息

```bash
# 查看 Skill 的 YAML frontmatter
head -20 <skill目录>/SKILL.md
```

### 查看版本信息

```bash
# 提取 version 字段
grep -E 'version:' <skill目录>/SKILL.md
```

### 查看 CHANGELOG

```bash
cat <skill目录>/CHANGELOG.md
```

---

## 查询 Skill 状态

### 是否为 Git 仓库

```bash
# 检查是否为 Git 仓库
git -C <skill目录> status

# 查看未提交的变更
git -C <skill目录> diff

# 查看最近的提交
git -C <skill目录> log --oneline -5
```

### 检查是否与远程同步

```bash
# 查看远程仓库信息
git -C <skill目录> remote -v

# 检查本地与远程的差异
git -C <skill目录> fetch --dry-run
```

---

## 批量查询

```bash
# 列出所有 Skill 及其版本
for d in ~/.claude/skills/*/; do
  name=$(basename "$d")
  version=$(grep -oP 'version:\s*\K[^\s]+' "$d/SKILL.md" 2>/dev/null || echo "未知")
  echo "$name: $version"
done
```

---

## 常见查询场景

| 场景 | 操作 |
|------|------|
| 想看看有哪些 Skill 可用 | 列出 skills 目录 |
| 想知道某个 Skill 的版本 | 查看 SKILL.md 的 version 字段 |
| 想确认 Skill 是否正确安装 | 运行 validate_skill.py |
| 想检查 Skill 是否通用 | 运行 check_cross_platform.py |
| 想知道 Skill 最近改了什么 | 查看 CHANGELOG.md 或 git log |
| 想确认 Skill 是否有未提交的修改 | git status |
