"""Generate CHANGELOG.md from git commit history.

Usage:
    python generate_changelog.py <path-to-skill-directory>
    python generate_changelog.py <path-to-skill-directory> --since v1.0.0
    python generate_changelog.py <path-to-skill-directory> --output CHANGELOG.md
"""

import sys
import os
import subprocess
import json
from pathlib import Path
from datetime import datetime


def get_git_log(skill_path, since=None):
    """Get git log for the skill directory."""
    try:
        cmd = ["git", "-C", skill_path, "log", "--pretty=format:%H|%ai|%s"]
        if since:
            cmd.append(f"{since}..HEAD")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            return []
        return result.stdout.strip().split("\n") if result.stdout.strip() else []
    except Exception as e:
        print(f"获取 git log 失败: {e}")
        return []


def classify_commit(message):
    """Classify commit as feat, fix, or chore."""
    msg_lower = message.lower()
    if msg_lower.startswith("feat") or "add" in msg_lower:
        return "feat"
    elif msg_lower.startswith("fix") or "fix" in msg_lower or "bug" in msg_lower:
        return "fix"
    else:
        return "chore"


def parse_commits(log_lines):
    """Parse git log lines into structured commits."""
    commits = []
    for line in log_lines:
        if not line:
            continue
        parts = line.split("|", 2)
        if len(parts) < 3:
            continue
        commit_hash = parts[0][:7]
        date_str = parts[1].strip()[:10]
        message = parts[2].strip()
        commits.append({
            "hash": commit_hash,
            "date": date_str,
            "message": message,
            "type": classify_commit(message),
        })
    return commits


def generate_changelog(skill_path, commits, skill_name=None):
    """Generate CHANGELOG.md content."""
    if not skill_name:
        skill_name = os.path.basename(skill_path)

    today = datetime.now().strftime("%Y-%m-%d")

    lines = [
        f"# Changelog - {skill_name}",
        "",
    ]

    # Group by type
    feats = [c for c in commits if c["type"] == "feat"]
    fixes = [c for c in commits if c["type"] == "fix"]
    chores = [c for c in commits if c["type"] == "chore"]

    # Group by date
    from itertools import groupby
    sorted_commits = sorted(commits, key=lambda c: c["date"], reverse=True)

    for date, group in groupby(sorted_commits, key=lambda c: c["date"]):
        group_list = list(group)
        lines.append(f"## {date}")
        lines.append("")

        for c in group_list:
            prefix = {"feat": "Added", "fix": "Fixed", "chore": "Changed"}[c["type"]]
            lines.append(f"- {prefix}: {c['message']} (`{c['hash']}`)")

        lines.append("")

    if not commits:
        lines.append("暂无提交记录。")
        lines.append("")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("用法: python generate_changelog.py <skill目录> [--since <tag>] [--output <文件>]")
        sys.exit(1)

    skill_path = sys.argv[1]
    since = None
    output_file = None

    if "--since" in sys.argv:
        idx = sys.argv.index("--since")
        if idx + 1 < len(sys.argv):
            since = sys.argv[idx + 1]

    if "--output" in sys.argv:
        idx = sys.argv.index("--output")
        if idx + 1 < len(sys.argv):
            output_file = sys.argv[idx + 1]
    else:
        output_file = str(Path(skill_path) / "CHANGELOG.md")

    # Check if git repo
    if not (Path(skill_path) / ".git").exists():
        print(f"警告: {skill_path} 不是 git 仓库，无法生成 CHANGELOG")
        sys.exit(1)

    log_lines = get_git_log(skill_path, since)
    commits = parse_commits(log_lines)

    if not commits:
        print("未找到任何提交记录")
        sys.exit(0)

    changelog = generate_changelog(skill_path, commits)

    if output_file == "-":
        print(changelog)
    else:
        Path(output_file).write_text(changelog, encoding="utf-8")
        print(f"✅ CHANGELOG 已生成: {output_file}")
        print(f"   包含 {len(commits)} 条提交记录")


if __name__ == "__main__":
    main()
