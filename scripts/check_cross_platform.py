"""Check a Skill's SKILL.md for cross-platform compatibility issues.

Based on the "三纯净原则" (Three Purity Principle):
1. Pure text - no platform-specific triggers (@, /, !)
2. Capability descriptions - no hardcoded tool names
3. Relative paths - no hardcoded paths

Usage:
    python check_cross_platform.py <path-to-skill-directory>
    python check_cross_platform.py <path-to-skill-directory> --json
"""

import sys
import os
import re
from pathlib import Path
import json


# Platform-specific trigger patterns to detect
PLATFORM_TRIGGERS = [
    (r'(?<!\w)@\w+', "@mention 触发符 (如 @团队成员)"),
    (r'(?<!\w)/[a-z-]+', "/ 命令触发符 (如 /cmd, /ticket)"),
    (r'(?<!\w)![a-z-]+', "! 触发符 (如 !bash)"),
]

# Hardcoded tool names - these vary across platforms
HARDCODED_TOOLS = [
    (r'\bBash\b', "Bash 工具名 (Claude 专有，Codex 用 Shell，Cursor 用 Terminal)"),
    (r'\bWebFetch\b', "WebFetch 工具名 (Claude 专有)"),
    (r'\bRead\b', "Read 工具名 (可能是硬编码工具名)"),
    (r'\bEdit\b', "Edit 工具名 (可能是硬编码工具名)"),
    (r'\bGlob\b', "Glob 工具名 (可能是硬编码工具名)"),
    (r'\bGrep\b', "Grep 工具名 (可能是硬编码工具名)"),
]

# Hardcoded platform paths
HARDCODED_PATHS = [
    (r'~/.claude/', "Claude Code 专有路径"),
    (r'~/.aone_copilot/', "Aone Copilot 专有路径"),
    (r'~/.codex/', "Codex 专有路径"),
    (r'~/.cursor/', "Cursor 专有路径"),
    (r'process\.env\.', "环境变量路径 (平台相关)"),
]


def check_purity(skill_path):
    """Run all cross-platform checks. Returns (violations, info)."""
    path = Path(skill_path) / "SKILL.md"
    if not path.exists():
        return [f"找不到 SKILL.md: {path}"], {}

    content = path.read_text(encoding="utf-8")
    violations = []
    info = {"file": str(path), "lines": content.count(chr(10)) + 1}

    # Check 1: Platform triggers
    trigger_count = 0
    for pattern, desc in PLATFORM_TRIGGERS:
        matches = re.findall(pattern, content)
        # Filter out common false positives (URLs, email, code examples in backticks)
        real_matches = []
        for m in matches:
            # Skip if inside backticks
            line_start = content.rfind("\n", 0, content.find(m)) + 1
            line = content[line_start:content.find("\n", content.find(m))]
            if "`" + m + "`" not in line and "`" not in line.split(m)[0].split("\n")[-1]:
                real_matches.append(m)

        if real_matches:
            violations.append(f"[平台触发符] {desc}: 发现 {len(real_matches)} 处")
            trigger_count += len(real_matches)

    # Check 2: Hardcoded tool names
    tool_count = 0
    for pattern, desc in HARDCODED_TOOLS:
        matches = re.findall(pattern, content)
        if matches:
            # Only flag if appears as a command/tool reference (not in code blocks)
            violations.append(f"[工具名] {desc}: 发现 {len(matches)} 处")
            tool_count += len(matches)

    # Check 3: Hardcoded paths
    path_count = 0
    for pattern, desc in HARDCODED_PATHS:
        matches = re.findall(pattern, content)
        if matches:
            violations.append(f"[路径] {desc}: 发现 {len(matches)} 处")
            path_count += len(matches)

    # Check 4: Has HTML comment isolation (best practice)
    has_isolation = "<!-- platform:" in content
    info["has_platform_isolation"] = has_isolation

    # Check 5: description mentions platform-specific names
    # (read frontmatter description)
    desc_match = re.search(r'description:\s*(.+)', content)
    if desc_match:
        desc = desc_match.group(1).strip()
        platform_names = ["Claude Code", "Aone", "Copilot", "Cursor", "Codex", "Accio"]
        mentioned = [p for p in platform_names if p.lower() in desc.lower()]
        if mentioned:
            violations.append(f"[description] 提到了具体平台名: {', '.join(mentioned)}。建议使用通用描述")

    info["total_violations"] = len(violations)
    info["by_category"] = {
        "triggers": trigger_count,
        "tools": tool_count,
        "paths": path_count,
    }

    return violations, info


def main():
    if len(sys.argv) < 2:
        print("用法: python check_cross_platform.py <skill目录> [--json]")
        sys.exit(1)

    skill_path = sys.argv[1]
    use_json = "--json" in sys.argv

    violations, info = check_purity(skill_path)

    if use_json:
        result = {
            "compatible": len(violations) == 0,
            "violations": violations,
            "info": info,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        skill_name = os.path.basename(skill_path)
        print(f"=== 跨平台兼容性检查: {skill_name} ===")
        print(f"文件: {info.get('file', 'N/A')}")
        print(f"行数: {info.get('lines', 'N/A')}")
        print()

        if info.get("has_platform_isolation"):
            print("✅ 检测到 HTML 注释隔离 (<!-- platform: ... -->)")
        else:
            print("ℹ️  未使用 HTML 注释隔离（如有平台特定内容建议添加）")
        print()

        cats = info.get("by_category", {})
        print(f"扫描结果: 触发符 {cats.get('triggers', 0)} | 工具名 {cats.get('tools', 0)} | 路径 {cats.get('paths', 0)}")
        print()

        if violations:
            print(f"❌ 发现 {len(violations)} 个跨平台兼容性问题:")
            for i, v in enumerate(violations, 1):
                print(f"  {i}. {v}")
        else:
            print("✅ 未发现跨平台兼容性问题！")

    sys.exit(1 if violations else 0)


if __name__ == "__main__":
    main()
