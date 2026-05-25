"""Update version number in a Skill's SKILL.md frontmatter.

Usage:
    python bump_version.py <path-to-skill-directory> [major|minor|patch]
    python bump_version.py <path-to-skill-directory> --set 2.0.0

Defaults to patch bump if no level specified.
"""

import sys
import os
import re
from pathlib import Path


def read_skill_md(skill_path):
    """Read SKILL.md content."""
    path = Path(skill_path) / "SKILL.md"
    if not path.exists():
        print(f"错误: 找不到 {path}")
        sys.exit(1)
    return path.read_text(encoding="utf-8"), path


def bump_version(current, level="patch"):
    """Bump semantic version."""
    parts = current.split(".")
    if len(parts) != 3:
        raise ValueError(f"无法解析版本号: {current}")

    try:
        major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        raise ValueError(f"版本号包含非数字: {current}")

    if level == "major":
        return f"{major + 1}.0.0"
    elif level == "minor":
        return f"{major}.{minor + 1}.0"
    else:
        return f"{major}.{minor}.{patch + 1}"


def update_version_in_content(content, new_version):
    """Update version in YAML frontmatter and metadata.version."""

    # Strategy 1: update metadata.version field
    def replace_metadata_version(match):
        indent = match.group(1)
        return f"{indent}version: {new_version}"

    new_content = re.sub(
        r'^(\s+)version:\s*.+$',
        replace_metadata_version,
        content,
        flags=re.MULTILINE,
    )

    # Strategy 2: update top-level version field
    def replace_top_version(match):
        return f"version: {new_version}"

    new_content = re.sub(
        r'^version:\s*.+$',
        replace_top_version,
        new_content,
        flags=re.MULTILINE,
    )

    return new_content


def main():
    if len(sys.argv) < 2:
        print("用法: python bump_version.py <skill目录> [major|minor|patch]")
        print("      python bump_version.py <skill目录> --set <版本号>")
        sys.exit(1)

    skill_path = sys.argv[1]

    if "--set" in sys.argv:
        idx = sys.argv.index("--set")
        if idx + 1 >= len(sys.argv):
            print("错误: --set 需要指定版本号")
            sys.exit(1)
        new_version = sys.argv[idx + 1]
    else:
        level = sys.argv[2] if len(sys.argv) > 2 else "patch"
        if level not in ("major", "minor", "patch"):
            print(f"错误: 未知的升级级别 '{level}'，请使用 major/minor/patch")
            sys.exit(1)

        # Find current version
        content, _ = read_skill_md(skill_path)
        version_match = re.search(r'version:\s*([^\s\n]+)', content)
        if not version_match:
            print("错误: 在 SKILL.md 中未找到 version 字段")
            sys.exit(1)

        current = version_match.group(1)
        new_version = bump_version(current, level)
        print(f"版本升级: {current} -> {new_version}")

    # Update the file
    content, skill_md_path = read_skill_md(skill_path)
    new_content = update_version_in_content(content, new_version)

    if new_content == content:
        print("警告: 未检测到版本号变化，文件未修改")
    else:
        skill_md_path.write_text(new_content, encoding="utf-8")
        print(f"✅ 版本已更新为 {new_version}")
        print(f"   文件: {skill_md_path}")


if __name__ == "__main__":
    main()
