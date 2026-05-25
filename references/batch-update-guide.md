# 批量更新 Skill 详细指南

## 功能概述

当管理多个 Skill 时，批量操作变得必要。本文档覆盖：
- 版本号批量管理
- CHANGELOG 维护
- 批量评测
- 废弃与告警机制

---

## 版本号管理

### 语义化版本策略

遵循 `major.minor.patch` 格式：
- **major**：不兼容的大改动（如重写工作流、改变输出格式）
- **minor**：向后兼容的新功能（如新增步骤、新增可选参数）
- **patch**：向后兼容的 bug 修复（如修正错别字、修复错误处理）

### 单 Skill 版本升级

```bash
# 补丁升级 (1.0.0 -> 1.0.1)
python scripts/bump_version.py <skill目录> patch

# 次版本升级 (1.0.1 -> 1.1.0)
python scripts/bump_version.py <skill目录> minor

# 主版本升级 (1.1.0 -> 2.0.0)
python scripts/bump_version.py <skill目录> major

# 直接设置版本
python scripts/bump_version.py <skill目录> --set 2.0.0
```

### 批量版本升级

```bash
# 批量 patch 升级所有 skill
for d in ~/.claude/skills/*/; do
  echo "升级: $(basename $d)"
  python scripts/bump_version.py "$d" patch
done
```

---

## CHANGELOG 维护

### 生成 CHANGELOG

```bash
# 生成完整 CHANGELOG
python scripts/generate_changelog.py <skill目录>

# 从特定 tag 开始
python scripts/generate_changelog.py <skill目录> --since v1.0.0

# 输出到指定文件
python scripts/generate_changelog.py <skill目录> --output CHANGELOG.md

# 输出到终端
python scripts/generate_changelog.py <skill目录> --output -
```

### CHANGELOG 格式规范

推荐格式：
```markdown
# Changelog - skill-name

## 2026-01-15

- Added: 新增跨平台兼容性检查 (`abc1234`)
- Fixed: 修复 description 过长导致的触发失败 (`def5678`)
- Changed: 优化发布流程文档 (`ghi9012`)
```

### 提交信息规范

为了生成有效的 CHANGELOG，提交信息建议遵循：
- `feat: 描述` - 新功能
- `fix: 描述` - 问题修复
- `chore: 描述` - 维护性工作

---

## 批量评测

### 批量运行结构验证

```bash
# 验证所有 skill 的结构完整性
for d in ~/.claude/skills/*/; do
  echo "=== 验证: $(basename $d) ==="
  python scripts/validate_skill.py "$d" --json 2>/dev/null | \
    python -c "import sys,json; d=json.load(sys.stdin); print('✅' if d['valid'] else '❌', d.get('errors',[]))"
done
```

### 批量运行跨平台检查

```bash
# 检查所有 skill 的跨平台兼容性
for d in ~/.claude/skills/*/; do
  echo "=== 兼容性: $(basename $d) ==="
  python scripts/check_cross_platform.py "$d" --json 2>/dev/null | \
    python -c "import sys,json; d=json.load(sys.stdin); print('✅' if d['compatible'] else f'❌ {len(d[\"violations\"])}个问题')"
done
```

### 批量评测报告

```bash
# 生成全量 skill 健康报告
echo "# Skill 健康报告 ($(date +%Y-%m-%d))" > skill-health-report.md
echo "" >> skill-health-report.md

for d in ~/.claude/skills/*/; do
  name=$(basename "$d")
  echo "## $name" >> skill-health-report.md
  
  # 版本信息
  version=$(grep -oP 'version:\s*\K[^\s]+' "$d/SKILL.md" 2>/dev/null || echo "未知")
  echo "- 版本: $version" >> skill-health-report.md
  
  # 结构验证
  valid=$(python scripts/validate_skill.py "$d" --json 2>/dev/null | python -c "import sys,json; print(json.load(sys.stdin)['valid'])")
  echo "- 结构: $([ "$valid" = "True" ] && echo '✅ 通过' || echo '❌ 有问题')" >> skill-health-report.md
  
  # 跨平台
  compat=$(python scripts/check_cross_platform.py "$d" --json 2>/dev/null | python -c "import sys,json; print(json.load(sys.stdin)['compatible'])")
  echo "- 跨平台: $([ "$compat" = "True" ] && echo '✅ 兼容' || echo '⚠️ 有警告')" >> skill-health-report.md
  
  echo "" >> skill-health-report.md
done

echo "报告已生成: skill-health-report.md"
```

---

## 废弃与告警机制

### 标记废弃版本

在旧版 SKILL.md 的 description 中添加废弃标记：

```yaml
description: >
  [DEPRECATED] 请升级到 v2.0。旧版工单处理技能，不再维护。
  新版请使用 skill-name@v2。
```

### 批量检查过期 Skill

```bash
# 查找标记为 DEPRECATED 的 skill
grep -r "DEPRECATED" ~/.claude/skills/*/SKILL.md
```

### 发布通知

在团队 IM 中建立 "Skill 发版机器人"：
- 监听 git tag 事件
- 自动推送更新通知
- 包含 CHANGELOG 链接

---

## 批量更新工作流

### 场景一：全部 Skill 小版本升级

```bash
# 1. 逐个升级 patch 版本
for d in ~/.claude/skills/*/; do
  python scripts/bump_version.py "$d" patch
done

# 2. 更新 CHANGELOG
for d in ~/.claude/skills/*/; do
  if [ -d "$d/.git" ]; then
    python scripts/generate_changelog.py "$d"
  fi
done

# 3. 验证
for d in ~/.claude/skills/*/; do
  python scripts/validate_skill.py "$d"
done
```

### 场景二：批量跨平台适配

```bash
# 为目标平台生成适配版本
TARGET="cursor"
OUTPUT_DIR="./${TARGET}-skills"

for d in ~/.claude/skills/*/; do
  name=$(basename "$d")
  python scripts/migrate_platform.py "$d" --target "$TARGET" --output "$OUTPUT_DIR/$name/SKILL.md"
done
```

---

## 更新注意事项

1. **更新前备份**：批量操作前建议创建 git commit 或备份
2. **逐项验证**：每次批量修改后运行结构验证
3. **渐进式发布**：先在少数 Skill 上测试，确认无误后再全量操作
4. **记录变更**：所有批量操作都应有对应的 CHANGELOG 条目
