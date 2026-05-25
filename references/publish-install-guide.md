# 一键发布/安装 Skill 详细指南

## 发布流程总览

```
编写完成 → 验证结构 → 提交到 Git → 推送到远程 → 平台发布 → 审核通过 → 可安装
```

## 发布方式

### 方式一：Aone 开放平台（推荐用于内部 Skill）

Aone Skills 平台支持两种发布方式：

#### Git 仓库发布（推荐）

1. 在 Aone 开放平台创建 Skill，自动生成对应的 Git 仓库
2. 将本地 Skill 代码 push 到该仓库的 `main` 分支（注意：是 `main` 不是 `master`）
3. 回到 Aone Skill 页面点击"发布"
4. 审核通过后发布成功，自动生成 `package.json` 做版本控制

#### Zip 包发布

1. 将 Skill 目录打包为 zip
2. 在 Aone 平台上传 zip 包
3. 填写版本信息和更新说明
4. 提交审核

### 方式二：skills.sh（外部开源平台）

```bash
# 发布到 skills.sh 平台
npx skills publish
```

### 方式三：ClawHub（社区平台）

```bash
# 发布到 ClawHub
clawhub publish
```

### 方式四：直接分发

将 Skill 目录压缩为 zip 文件，通过任意渠道分发。

---

## 发布前检查清单

| 检查项 | 命令/方法 |
|--------|----------|
| 结构完整性 | `python scripts/validate_skill.py <skill目录>` |
| 跨平台兼容性 | `python scripts/check_cross_platform.py <skill目录>` |
| description 中性化 | 检查 description 是否提到了具体平台名 |
| 版本号正确 | 确认 `metadata.version` 已更新 |
| CHANGELOG 已更新 | 检查 `CHANGELOG.md` 是否包含本次变更 |

---

## 安装方式

### Aone Copilot

```bash
# 方式一：从 Aone Skill Market 一键安装（通过 UI 操作）

# 方式二：使用 aone-kit CLI
aone-kit skill install <skill-name>

# 全局安装
aone-kit skill install <skill-name> --global

# 指定安装目录
aone-kit skill install <skill-name> --location ~/.aone_copilot/skills

# 方式三：手动安装
unzip my-skill.zip -d ~/.aone_copilot/skills/

# 方式四：直接创建
mkdir -p ~/.aone_copilot/skills/my-skill
# 然后创建 SKILL.md 文件
```

### Claude Code

```bash
# 将 Skill 目录放入 skills 目录
cp -r my-skill ~/.claude/skills/

# 或通过 plugin marketplace 安装
```

### QCoder

```bash
# 项目级安装
unzip my-skill.zip -d .skills/
```

### AccioWork

通过平台 UI 上传 Skill 安装包即可。

### 通用安装

```bash
# 使用符号链接（推荐开发时使用）
ln -s $(pwd)/my-skill ~/.agents/skills/my-skill
```

---

## 版本管理建议

1. **使用语义化版本**：`major.minor.patch`（如 `1.2.0`）
2. **每次发布前 bump 版本**：`python scripts/bump_version.py <skill目录> patch`
3. **维护 CHANGELOG.md**：`python scripts/generate_changelog.py <skill目录>`
4. **在 description 中标记废弃版本**：`[DEPRECATED] 请升级到 v2.0`

---

## 各平台 Skill 目录位置对照

| 平台 | Skill 目录 |
|------|-----------|
| Claude Code | `~/.claude/skills/` |
| Aone Copilot | `~/.aone_copilot/skills/` |
| QCoder | `.skills/`（项目级） |
| AccioWork | 通过 UI 上传 |
| Codex | `~/.codex/skills/` |
| Cursor | `~/.cursor/skills/` |
