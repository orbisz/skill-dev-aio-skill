# Skill 评测与跑分详细指南

## 评测核心理念

Skill 开发的核心瓶颈不在"写"，而在"改完之后让 Agent 看到改完的版本"。
评测驱动开发（Eval-Driven Development）通过预设回归用例，每次改完跑一遍，通过率不达标自动阻断，避免 Skill 越改越差。

## 评测流程

### 第 1 步：准备测试用例

测试用例应该覆盖：
- **正常场景**：典型的、预期的用户输入
- **边界场景**：参数不全、参数异常
- **变体场景**：同一种需求的不同说法

每个测试用例包含：
- `prompt`：用户的自然语言输入
- `expected_output`：期望的输出描述
- `files`：需要的输入文件（可选）

### 第 2 步：运行评测

使用 skill-creator 的评测流程：

1. 对每个测试用例，生成两个运行：
   - **with-skill**：加载当前 Skill 的执行结果
   - **baseline**：不加载 Skill（或加载旧版本）的执行结果

2. 对比两组结果，关注：
   - Skill 是否正确触发？
   - 输出是否符合预期？
   - 是否有不必要的步骤或输出？

### 第 3 步：量化评估

设定可客观验证的断言（assertions）：

**好的断言：**
- "输出包含 YAML frontmatter，有 name 和 description 字段"
- "生成的 SKILL.md 文件行数在 500 以内"
- "description 字段长度在 50-1024 字符之间"

**不好的断言：**
- "输出看起来不错"
- "代码质量好"

### 第 4 步：生成基准报告

```bash
python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>
```

生成 `benchmark.json` 和 `benchmark.md`，包含：
- 各配置的通过率（mean ± stddev）
- 耗时和 token 用量统计
- 与 baseline 的差异分析

### 第 5 步：迭代优化

1. 查看评测结果，识别失败案例
2. 分析失败原因（触发不准？流程有误？输出格式不对？）
3. 修改 SKILL.md
4. 重新运行评测
5. 确认通过率不低于上一版本

---

## 评测设计原则

### 二元评估 (Binary Eval)

使用 pass/fail 二元判断，避免主观打分。每个断言只回答"是"或"否"。

**示例：**
- ❌ `代码质量: 8/10`（主观）
- ✅ `生成的 name 字段符合 kebab-case 格式: pass`（客观）

### 覆盖率导向

确保测试用例覆盖 Skill 的所有功能点和边界情况。一个好的经验法则是：每个功能点至少有一个正向用例和一个异常用例。

### 回归保护

每次修改 SKILL.md 后必须通过所有已有评测。新增功能时同步新增测试用例。

---

## 工具链

### 使用 skill-creator 进行评测

skill-dev-aio 委托给 skill-creator 处理评测流程：

1. 调用 skill-creator 的 test case 创建能力
2. 利用 skill-creator 的并行执行能力跑测试
3. 使用 skill-creator 的 grading 和 benchmark 能力生成报告

### 使用自身脚本

```bash
# 验证 Skill 结构
python scripts/validate_skill.py <skill目录> --json

# 检查跨平台兼容性
python scripts/check_cross_platform.py <skill目录> --json

# 生成 CHANGELOG
python scripts/generate_changelog.py <skill目录>
```

---

## 常见评测指标

| 指标 | 说明 | 目标 |
|------|------|------|
| 触发率 | Skill 在应该触发时被触发的比例 | > 90% |
| 准确率 | Skill 输出符合预期的比例 | > 80% |
| 误触发率 | Skill 在不应触发时被触发的比例 | < 5% |
| 平均耗时 | Skill 执行的平均时间 | 视任务而定 |
| Token 消耗 | Skill 执行消耗的平均 token 数 | 越少越好 |

---

## 进阶：自动化评测门禁

在 CI/CD 中集成评测门禁：

```yaml
# 示例 GitHub Actions 配置
- name: Skill Eval Gate
  run: |
    python scripts/validate_skill.py my-skill
    python scripts/check_cross_platform.py my-skill
    # 运行 skill-creator 评测
    # 通过率低于上一版本则阻断
```
