#!/usr/bin/env python3
"""
同步本地 Unity 工程到指定 commit
确保工程处于正确的状态以便进行代码审查
"""
import os
import sys
import subprocess
import json
from pathlib import Path
from typing import Dict, Optional


def run_command(cmd: list, cwd: str = None) -> tuple[int, str, str]:
    """运行命令并返回结果"""
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return 1, "", "命令执行超时"
    except Exception as e:
        return 1, "", str(e)


def check_unity_project() -> bool:
    """检查当前目录是否为 Unity 项目"""
    assets_dir = Path("Assets")
    project_settings = Path("ProjectSettings")

    if not assets_dir.exists() or not project_settings.exists():
        print("❌ 错误：当前目录不是 Unity 项目根目录", file=sys.stderr)
        print("请进入 Unity 项目根目录（包含 Assets/ 和 ProjectSettings/ 的目录）", file=sys.stderr)
        return False

    return True


def check_git_repo() -> bool:
    """检查是否在 git 仓库中"""
    returncode, _, _ = run_command(["git", "rev-parse", "--git-dir"])

    if returncode != 0:
        print("❌ 错误：当前目录不是 git 仓库", file=sys.stderr)
        print("请在 git 管理的 Unity 项目中使用此 skill", file=sys.stderr)
        return False

    return True


def check_clean_working_tree() -> bool:
    """检查工作区是否干净"""
    returncode, stdout, _ = run_command(["git", "status", "--porcelain"])

    if returncode != 0:
        print("❌ 错误：无法检查 git 状态", file=sys.stderr)
        return False

    if stdout.strip():
        print("⚠️  警告：工作区有未提交的更改", file=sys.stderr)
        print("\n未提交的文件：", file=sys.stderr)
        print(stdout, file=sys.stderr)
        print("\n建议：", file=sys.stderr)
        print("1. 提交或暂存当前更改: git commit -am '...' 或 git stash", file=sys.stderr)
        print("2. 或者使用 --force 参数强制同步（会丢失本地更改！）", file=sys.stderr)
        return False

    return True


def get_current_branch() -> Optional[str]:
    """获取当前分支名"""
    returncode, stdout, _ = run_command(["git", "rev-parse", "--abbrev-ref", "HEAD"])

    if returncode == 0:
        return stdout.strip()
    return None


def fetch_from_remote() -> bool:
    """从远程仓库获取最新数据"""
    print("📥 正在从远程仓库获取最新数据...", file=sys.stderr)

    returncode, _, stderr = run_command(["git", "fetch", "origin"])

    if returncode != 0:
        print(f"❌ 错误：获取远程数据失败: {stderr}", file=sys.stderr)
        return False

    print("✅ 远程数据获取成功", file=sys.stderr)
    return True


def sync_to_commit(commit_sha: str, force: bool = False) -> Dict:
    """同步工程到指定 commit"""
    result = {
        "success": False,
        "commit": commit_sha,
        "previous_branch": None,
        "message": ""
    }

    # 1. 检查 Unity 项目
    if not check_unity_project():
        result["message"] = "不是 Unity 项目目录"
        return result

    # 2. 检查 git 仓库
    if not check_git_repo():
        result["message"] = "不是 git 仓库"
        return result

    # 3. 保存当前分支
    current_branch = get_current_branch()
    result["previous_branch"] = current_branch

    if current_branch == "HEAD":
        print("ℹ️  当前处于 detached HEAD 状态", file=sys.stderr)
    else:
        print(f"ℹ️  当前分支: {current_branch}", file=sys.stderr)

    # 4. 检查工作区是否干净（除非强制）
    if not force and not check_clean_working_tree():
        result["message"] = "工作区不干净"
        return result

    # 5. 从远程获取最新数据
    if not fetch_from_remote():
        result["message"] = "获取远程数据失败"
        return result

    # 6. 验证 commit 是否存在
    print(f"🔍 验证 commit {commit_sha}...", file=sys.stderr)
    returncode, _, stderr = run_command(["git", "cat-file", "-e", commit_sha])

    if returncode != 0:
        print(f"❌ 错误：commit {commit_sha} 不存在", file=sys.stderr)
        result["message"] = f"commit {commit_sha} 不存在"
        return result

    # 7. Checkout 到目标 commit
    print(f"🔄 正在切换到 commit {commit_sha}...", file=sys.stderr)

    cmd = ["git", "checkout", commit_sha]
    if force:
        cmd.append("--force")

    returncode, stdout, stderr = run_command(cmd)

    if returncode != 0:
        print(f"❌ 错误：切换失败: {stderr}", file=sys.stderr)
        result["message"] = f"切换到 commit 失败: {stderr}"
        return result

    # 8. 验证切换成功
    returncode, current_commit, _ = run_command(["git", "rev-parse", "HEAD"])

    if returncode == 0 and current_commit.strip().startswith(commit_sha):
        print(f"✅ 成功切换到 commit {commit_sha}", file=sys.stderr)
        print(f"ℹ️  工程已同步，可以开始审查", file=sys.stderr)
        result["success"] = True
        result["message"] = "同步成功"
    else:
        print(f"⚠️  切换可能未完全成功", file=sys.stderr)
        result["message"] = "同步状态不确定"

    return result


def restore_previous_state(branch_name: str) -> bool:
    """恢复到之前的分支或状态"""
    if not branch_name or branch_name == "HEAD":
        print("ℹ️  之前就是 detached HEAD 状态，无需恢复", file=sys.stderr)
        return True

    print(f"🔄 正在恢复到分支: {branch_name}...", file=sys.stderr)

    returncode, _, stderr = run_command(["git", "checkout", branch_name])

    if returncode != 0:
        print(f"❌ 错误：恢复分支失败: {stderr}", file=sys.stderr)
        print(f"请手动执行: git checkout {branch_name}", file=sys.stderr)
        return False

    print(f"✅ 已恢复到分支: {branch_name}", file=sys.stderr)
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python sync_project.py <commit-sha> [--force]", file=sys.stderr)
        print("", file=sys.stderr)
        print("同步本地 Unity 工程到指定 commit 状态", file=sys.stderr)
        print("", file=sys.stderr)
        print("参数:", file=sys.stderr)
        print("  commit-sha    要同步到的 commit ID", file=sys.stderr)
        print("  --force       强制同步，忽略未提交的更改（危险！）", file=sys.stderr)
        print("", file=sys.stderr)
        print("示例:", file=sys.stderr)
        print("  python sync_project.py abc123def456", file=sys.stderr)
        print("  python sync_project.py abc123 --force", file=sys.stderr)
        sys.exit(1)

    commit_sha = sys.argv[1]
    force = "--force" in sys.argv

    if force:
        print("⚠️  警告：使用 --force 参数，将丢失未提交的更改！", file=sys.stderr)

    # 同步工程
    result = sync_to_commit(commit_sha, force)

    # 输出 JSON 结果
    print(json.dumps(result, ensure_ascii=False, indent=2))

    # 设置退出码
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
