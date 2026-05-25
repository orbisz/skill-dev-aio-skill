"""Validate a Skill directory structure and SKILL.md content.

Usage:
    python validate_skill.py <path-to-skill-directory>
    python validate_skill.py <path-to-skill-directory> --json

Outputs validation results to stdout as JSON (with --json) or human-readable text.
Exit code 0 = valid, 1 = validation errors found.
"""

import sys
import os
import json
import re
from pathlib import Path


def parse_frontmatter(content):
    """Extract YAML frontmatter from SKILL.md content. Returns (dict, body) or (None, content)."""
    if not content.startswith("---"):
        return None, content

    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, content

    frontmatter_text = parts[1].strip()
    body = parts[2].strip()

    # Parse YAML key: value pairs, handle multiline values (>, |, indented continuation)
    fm = {}
    lines = frontmatter_text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" in stripped:
            key, _, value = stripped.partition(":")
            key = key.strip()
            value = value.strip().strip('"').strip("'")

            # Handle YAML block scalars: > (folded) or | (literal)
            if value in (">", "|"):
                # Collect indented continuation lines
                folded_lines = []
                i += 1
                while i < len(lines):
                    next_line = lines[i]
                    if not next_line.strip() or next_line.strip().startswith("#"):
                        i += 1
                        continue
                    # Check if it's indented (continuation) or a new key
                    if next_line.startswith(" ") or next_line.startswith("\t"):
                        folded_lines.append(next_line.strip())
                        i += 1
                    else:
                        break
                value = " ".join(folded_lines)

            fm[key] = value
        i += 1

    return fm, body


def validate_skill(skill_path):
    """Validate a skill directory. Returns list of error messages."""
    errors = []
    warnings = []
    info = {}

    path = Path(skill_path)
    if not path.exists():
        errors.append(f"目录不存在: {skill_path}")
        return errors, warnings, info

    # Check SKILL.md exists
    skill_md = path / "SKILL.md"
    if not skill_md.exists():
        errors.append("缺少 SKILL.md 文件")
        return errors, warnings, info

    # Read SKILL.md
    try:
        content = skill_md.read_text(encoding="utf-8")
    except Exception as e:
        errors.append(f"无法读取 SKILL.md: {e}")
        return errors, warnings, info

    # Check not empty
    if not content.strip():
        errors.append("SKILL.md 文件为空")
        return errors, warnings, info

    # Parse frontmatter
    fm, body = parse_frontmatter(content)
    if fm is None:
        errors.append("SKILL.md 缺少 YAML frontmatter（必须以 --- 开头）")
        return errors, warnings, info

    # Validate name
    name = fm.get("name", "")
    info["name"] = name
    if not name:
        errors.append("缺少必需字段: name")
    elif not re.match(r'^[a-z0-9][a-z0-9-]*$', name):
        errors.append(f"name 格式无效: '{name}'。只能使用小写字母、数字和连字符")
    elif len(name) > 64:
        errors.append(f"name 过长: {len(name)} 字符（最大 64 字符）")

    # Validate description
    desc = fm.get("description", "")
    info["description_length"] = len(desc)
    if not desc:
        errors.append("缺少必需字段: description")
    elif len(desc) > 1024:
        errors.append(f"description 过长: {len(desc)} 字符（最大 1024 字符）")
    elif len(desc) < 20:
        warnings.append(f"description 过短 ({len(desc)} 字符)，建议至少 50 字符以覆盖触发场景")

    # Check body length
    body_lines = body.count("\n") + 1 if body else 0
    info["body_lines"] = body_lines
    if body_lines > 500:
        warnings.append(f"SKILL.md 正文较长 ({body_lines} 行)，建议控制在 500 行以内，将详细内容移至 references/")

    # Check for HTML comment isolation (best practice)
    if "<!-- platform:" in content:
        info["has_platform_isolation"] = True

    # Check optional directories exist
    for d in ["scripts", "references", "assets"]:
        if (path / d).is_dir():
            info[f"has_{d}"] = True

    # Check scripts directory has Python files
    scripts_dir = path / "scripts"
    if scripts_dir.is_dir():
        py_files = list(scripts_dir.glob("*.py"))
        if py_files:
            info["script_count"] = len(py_files)

    # Check references directory
    refs_dir = path / "references"
    if refs_dir.is_dir():
        md_files = list(refs_dir.glob("*.md"))
        if md_files:
            info["reference_count"] = len(md_files)

    return errors, warnings, info


def main():
    if len(sys.argv) < 2:
        print("用法: python validate_skill.py <skill目录路径> [--json]")
        sys.exit(1)

    skill_path = sys.argv[1]
    use_json = "--json" in sys.argv

    errors, warnings, info = validate_skill(skill_path)

    if use_json:
        result = {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "info": info,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        skill_name = info.get("name", os.path.basename(skill_path))
        print(f"=== Skill 验证: {skill_name} ===")
        print(f"路径: {skill_path}")
        print(f"name: {info.get('name', 'N/A')}")
        print(f"description 长度: {info.get('description_length', 'N/A')} 字符")
        print(f"正文行数: {info.get('body_lines', 'N/A')}")
        print()

        if errors:
            print(f"❌ 发现 {len(errors)} 个错误:")
            for e in errors:
                print(f"  - {e}")
            print()

        if warnings:
            print(f"⚠️  发现 {len(warnings)} 个警告:")
            for w in warnings:
                print(f"  - {w}")
            print()

        if not errors:
            print("✅ 验证通过！")
            if warnings:
                print("   （有警告但无错误）")

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
