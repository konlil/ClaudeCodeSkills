#!/usr/bin/env python3
"""
获取 GitLab commit 的详细信息和代码变更
"""
import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, Optional

try:
    from dotenv import load_dotenv
    import requests
except ImportError:
    print("Error: 缺少依赖包。请运行: pip install python-dotenv requests")
    sys.exit(1)


def load_config() -> Dict[str, str]:
    """加载 GitLab 配置"""
    # 尝试从多个位置加载 .env 文件
    env_paths = [
        Path.cwd() / ".env",
        Path.home() / ".claude" / ".env",
        Path(__file__).parent.parent / ".env"
    ]

    for env_path in env_paths:
        if env_path.exists():
            load_dotenv(env_path)
            break

    gitlab_url = os.getenv("GITLAB_URL")
    gitlab_token = os.getenv("GITLAB_TOKEN")
    gitlab_project_id = os.getenv("GITLAB_PROJECT_ID")

    if not all([gitlab_url, gitlab_token, gitlab_project_id]):
        print("Error: 缺少 GitLab 配置。请设置以下环境变量：")
        print("  GITLAB_URL - GitLab 服务器地址")
        print("  GITLAB_TOKEN - 个人访问令牌")
        print("  GITLAB_PROJECT_ID - 项目 ID")
        sys.exit(1)

    return {
        "url": gitlab_url.rstrip("/"),
        "token": gitlab_token,
        "project_id": gitlab_project_id
    }


def get_commit_info(config: Dict[str, str], commit_sha: str) -> Optional[Dict[str, Any]]:
    """获取 commit 的详细信息"""
    api_url = f"{config['url']}/api/v4/projects/{config['project_id']}/repository/commits/{commit_sha}"

    headers = {
        "PRIVATE-TOKEN": config["token"]
    }

    try:
        response = requests.get(api_url, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: 获取 commit 信息失败: {e}", file=sys.stderr)
        return None


def get_commit_diff(config: Dict[str, str], commit_sha: str) -> Optional[str]:
    """获取 commit 的 diff"""
    api_url = f"{config['url']}/api/v4/projects/{config['project_id']}/repository/commits/{commit_sha}/diff"

    headers = {
        "PRIVATE-TOKEN": config["token"]
    }

    try:
        response = requests.get(api_url, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error: 获取 commit diff 失败: {e}", file=sys.stderr)
        return None


def format_commit_data(commit_info: Dict[str, Any], commit_diff: list) -> Dict[str, Any]:
    """格式化 commit 数据"""
    # 统计代码变更
    total_additions = 0
    total_deletions = 0
    changed_files = []

    for diff in commit_diff:
        changed_files.append({
            "path": diff.get("new_path", diff.get("old_path")),
            "old_path": diff.get("old_path"),
            "new_path": diff.get("new_path"),
            "new_file": diff.get("new_file", False),
            "deleted_file": diff.get("deleted_file", False),
            "renamed_file": diff.get("renamed_file", False),
            "diff": diff.get("diff", "")
        })

        # 简单统计行数（通过 diff 字符串）
        diff_text = diff.get("diff", "")
        total_additions += diff_text.count("\n+")
        total_deletions += diff_text.count("\n-")

    return {
        "id": commit_info["id"],
        "short_id": commit_info["short_id"],
        "title": commit_info["title"],
        "message": commit_info["message"],
        "author_name": commit_info["author_name"],
        "author_email": commit_info["author_email"],
        "authored_date": commit_info["authored_date"],
        "committer_name": commit_info["committer_name"],
        "committed_date": commit_info["committed_date"],
        "web_url": commit_info.get("web_url", ""),
        "stats": {
            "additions": total_additions,
            "deletions": total_deletions,
            "total": total_additions + total_deletions,
            "files_changed": len(changed_files)
        },
        "files": changed_files
    }


def process_single_commit(config: Dict[str, str], commit_sha: str, quiet: bool = False) -> Optional[Dict[str, Any]]:
    """处理单个 commit"""
    # 获取 commit 信息
    if not quiet:
        print(f"正在获取 commit {commit_sha} 的信息...", file=sys.stderr)
    commit_info = get_commit_info(config, commit_sha)

    if not commit_info:
        return None

    # 获取 commit diff
    if not quiet:
        print(f"正在获取 commit {commit_sha} 的变更...", file=sys.stderr)
    commit_diff = get_commit_diff(config, commit_sha)

    if commit_diff is None:
        return None

    # 格式化数据
    return format_commit_data(commit_info, commit_diff)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description='获取 GitLab commit 的详细信息',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 获取单个 commit
  python get_commit.py abc123def456

  # 批量获取多个 commits（逗号分隔）
  python get_commit.py abc123,def456,ghi789

  # 批量获取多个 commits（空格分隔）
  python get_commit.py abc123 def456 ghi789

  # 从文件读取 commit 列表
  python get_commit.py --from-file commits.txt

  # 从标准输入读取
  echo "abc123" | python get_commit.py --from-stdin
        '''
    )

    parser.add_argument('commits', nargs='*', help='Commit SHA(s)，可以是单个或多个，逗号或空格分隔')
    parser.add_argument('--from-file', type=str, help='从文件读取 commit 列表（每行一个）')
    parser.add_argument('--from-stdin', action='store_true', help='从标准输入读取 commit 列表')
    parser.add_argument('--batch', action='store_true', help='批量模式（自动处理多个 commits）')
    parser.add_argument('--quiet', action='store_true', help='安静模式（不输出进度信息）')

    args = parser.parse_args()

    # 收集所有 commit SHAs
    commit_shas = []

    if args.from_file:
        # 从文件读取
        try:
            with open(args.from_file, 'r') as f:
                commit_shas = [line.strip() for line in f if line.strip()]
        except Exception as e:
            print(f"Error: 读取文件失败: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.from_stdin:
        # 从标准输入读取
        try:
            commit_shas = [line.strip() for line in sys.stdin if line.strip()]
        except Exception as e:
            print(f"Error: 读取标准输入失败: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.commits:
        # 从命令行参数读取
        for commit_arg in args.commits:
            # 支持逗号分隔
            if ',' in commit_arg:
                commit_shas.extend([c.strip() for c in commit_arg.split(',') if c.strip()])
            else:
                commit_shas.append(commit_arg.strip())
    else:
        parser.print_help()
        sys.exit(1)

    if not commit_shas:
        print("Error: 没有提供 commit SHA", file=sys.stderr)
        sys.exit(1)

    # 加载配置
    config = load_config()

    # 处理 commits
    if len(commit_shas) == 1:
        # 单个 commit
        result = process_single_commit(config, commit_shas[0], args.quiet)
        if result:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            sys.exit(1)
    else:
        # 批量处理多个 commits
        if not args.quiet:
            print(f"正在批量处理 {len(commit_shas)} 个 commits...", file=sys.stderr)

        results = []
        failed = []

        for i, commit_sha in enumerate(commit_shas, 1):
            if not args.quiet:
                print(f"[{i}/{len(commit_shas)}] 处理 {commit_sha}...", file=sys.stderr)

            result = process_single_commit(config, commit_sha, quiet=True)
            if result:
                results.append(result)
            else:
                failed.append(commit_sha)

        # 输出批量结果
        output = {
            "total": len(commit_shas),
            "success": len(results),
            "failed": len(failed),
            "failed_commits": failed,
            "commits": results
        }

        print(json.dumps(output, ensure_ascii=False, indent=2))

        if not args.quiet and failed:
            print(f"\n警告: {len(failed)} 个 commits 处理失败", file=sys.stderr)


if __name__ == "__main__":
    main()
