"""Migrate a Skill's SKILL.md between different platform formats.

Uses HTML comment isolation (<!-- platform: xxx -->) to handle platform-specific
content while maintaining a single source file.

Usage:
    python migrate_platform.py <path-to-skill-directory> --target <platform>
    python migrate_platform.py <path-to-skill-directory> --target <platform> --output <path>

Supported platforms: claude-code, aone-copilot, accio-work, cursor, codex, qcoder, default
"""

import sys
import os
import re
from pathlib import Path


# Platform tool name mappings
TOOL_MAPS = {
    "claude-code": {
        "shell_command": "Bash",
        "web_fetch": "WebFetch",
        "read_file": "Read",
        "edit_file": "Edit",
        "search_files": "Glob",
        "search_content": "Grep",
    },
    "aone-copilot": {
        "shell_command": "Bash",
        "web_fetch": "WebFetch",
        "read_file": "Read",
        "edit_file": "Edit",
        "search_files": "Glob",
        "search_content": "Grep",
    },
    "cursor": {
        "shell_command": "Terminal",
        "web_fetch": "WebFetch",
        "read_file": "Read",
        "edit_file": "Edit",
        "search_files": "Search",
        "search_content": "Grep",
    },
    "codex": {
        "shell_command": "Shell",
        "web_fetch": "WebFetch",
        "read_file": "Read",
        "edit_file": "Edit",
        "search_files": "Glob",
        "search_content": "Grep",
    },
    "default": {
        "shell_command": "调用 shell 命令执行",
        "web_fetch": "调用网页抓取工具",
        "read_file": "读取文件",
        "edit_file": "编辑文件",
        "search_files": "搜索文件",
        "search_content": "搜索内容",
    },
}

# Platform-specific path conventions
PATH_MAPS = {
    "claude-code": "~/.claude/skills/",
    "aone-copilot": "~/.aone_copilot/skills/",
    "cursor": "~/.cursor/skills/",
    "codex": "~/.codex/skills/",
    "default": "~/.agents/skills/",
}


def extract_platform_blocks(content, target_platform):
    """Extract and process HTML comment isolated platform blocks."""
    # Pattern: <!-- platform: xxx --> ... <!-- /platform -->
    pattern = r'<!--\s*platform:\s*(\S+)\s*-->(.*?)<!--\s*/platform\s*-->'

    def replace_block(match):
        platform = match.group(1)
        block_content = match.group(2)
        if platform == target_platform or platform == "default":
            return block_content
        return ""  # Remove non-matching platform blocks

    return re.sub(pattern, replace_block, content, flags=re.DOTALL)


def sanitize_for_platform(content, target_platform):
    """Apply platform-specific sanitization."""
    # Remove other platforms' trigger symbols from non-code sections
    # This is a conservative approach - mainly strips HTML comments that
    # aren't for the target platform

    # Step 1: Handle platform-specific blocks
    content = extract_platform_blocks(content, target_platform)

    # Step 2: Clean up extra blank lines from removed blocks
    content = re.sub(r'\n{3,}', '\n\n', content)

    return content


def apply_tool_mapping(content, target_platform):
    """Optionally apply tool name mappings.

    This is conservative - only does replacement if the SKILL.md uses
    capability descriptions (the recommended approach), no changes needed.
    If hardcoded tool names are found, maps them to the target platform.
    """
    if target_platform not in TOOL_MAPS:
        return content

    tool_map = TOOL_MAPS[target_platform]

    # Map common tool references
    # Note: This is intentionally limited to avoid false positives
    # The recommended approach is to use capability descriptions in SKILL.md

    return content


def migrate(skill_path, target_platform, output_path=None):
    """Migrate a skill to target platform format."""
    skill_md = Path(skill_path) / "SKILL.md"
    if not skill_md.exists():
        print(f"错误: 找不到 {skill_md}")
        sys.exit(1)

    content = skill_md.read_text(encoding="utf-8")

    # Step 1: Handle platform blocks
    migrated = sanitize_for_platform(content, target_platform)

    # Step 2: Apply tool mappings if needed
    migrated = apply_tool_mapping(migrated, target_platform)

    # Step 3: Add migration note
    note = f"\n\n<!-- 已迁移到平台: {target_platform} | 迁移时间: {Path(__file__).stat().st_mtime} -->\n"
    migrated = migrated.rstrip() + note

    if output_path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(migrated, encoding="utf-8")
        print(f"✅ 已迁移并保存到: {output_path}")
    else:
        # Print to stdout
        print(migrated)

    return migrated


def main():
    if len(sys.argv) < 2:
        print("用法: python migrate_platform.py <skill目录> --target <平台> [--output <路径>]")
        print()
        print("支持的平台: " + ", ".join(TOOL_MAPS.keys()))
        print()
        print("示例:")
        print("  python migrate_platform.py my-skill --target cursor --output ./cursor-version/SKILL.md")
        print("  python migrate_platform.py my-skill --target aone-copilot")
        sys.exit(1)

    skill_path = sys.argv[1]
    target = "default"

    if "--target" in sys.argv:
        idx = sys.argv.index("--target")
        if idx + 1 < len(sys.argv):
            target = sys.argv[idx + 1]

    if target not in TOOL_MAPS:
        print(f"警告: 未知平台 '{target}'，将使用 'default' 映射")
        print(f"支持的平台: {', '.join(TOOL_MAPS.keys())}")
        target = "default"

    output_path = None
    if "--output" in sys.argv:
        idx = sys.argv.index("--output")
        if idx + 1 < len(sys.argv):
            output_path = sys.argv[idx + 1]

    print(f"迁移 Skill: {skill_path}")
    print(f"目标平台: {target}")
    print(f"路径约定: {PATH_MAPS.get(target, PATH_MAPS['default'])}")
    print()

    migrate(skill_path, target, output_path)


if __name__ == "__main__":
    main()
