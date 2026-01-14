#!/usr/bin/env python3
"""
根据自然语言搜索 GitLab commits
"""
import os
import sys
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

try:
    from dotenv import load_dotenv
    import requests
except ImportError:
    print("Error: 缺少依赖包。请运行: pip install python-dotenv requests")
    sys.exit(1)


def load_config() -> Dict[str, str]:
    """加载 GitLab 配置"""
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
        print("Error: 缺少 GitLab 配置", file=sys.stderr)
        sys.exit(1)

    return {
        "url": gitlab_url.rstrip("/"),
        "token": gitlab_token,
        "project_id": gitlab_project_id
    }


def parse_time_query(query: str) -> Optional[datetime]:
    """解析时间相关的查询"""
    query_lower = query.lower()

    now = datetime.now()

    if "今天" in query_lower or "today" in query_lower:
        return now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif "昨天" in query_lower or "yesterday" in query_lower:
        return (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    elif "最近" in query_lower or "recent" in query_lower:
        return now - timedelta(days=7)
    elif "这周" in query_lower or "this week" in query_lower:
        return now - timedelta(days=now.weekday())
    elif "上周" in query_lower or "last week" in query_lower:
        return now - timedelta(days=now.weekday() + 7)

    return None


def search_commits(
    config: Dict[str, str],
    query: str = "",
    since: Optional[datetime] = None,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """搜索 commits"""
    api_url = f"{config['url']}/api/v4/projects/{config['project_id']}/repository/commits"

    headers = {
        "PRIVATE-TOKEN": config["token"]
    }

    params = {
        "per_page": limit
    }

    # 添加时间过滤
    if since:
        params["since"] = since.isoformat()

    try:
        response = requests.get(api_url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        commits = response.json()

        # 如果有关键词查询，进行过滤
        if query:
            query_lower = query.lower()
            filtered_commits = []
            for commit in commits:
                # 搜索 commit 消息和标题
                if (query_lower in commit.get("title", "").lower() or
                    query_lower in commit.get("message", "").lower()):
                    filtered_commits.append(commit)
            return filtered_commits

        return commits

    except requests.exceptions.RequestException as e:
        print(f"Error: 搜索 commits 失败: {e}", file=sys.stderr)
        return []


def format_commit_summary(commit: Dict[str, Any]) -> Dict[str, Any]:
    """格式化 commit 摘要"""
    return {
        "id": commit["id"],
        "short_id": commit["short_id"],
        "title": commit["title"],
        "author_name": commit["author_name"],
        "authored_date": commit["authored_date"],
        "web_url": commit.get("web_url", "")
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description='搜索 GitLab commits',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 基本搜索
  python search_commits.py "最近的提交"
  python search_commits.py "关于UI的改动"

  # 自动选择第一个结果
  python search_commits.py "最近的提交" --auto

  # 自动选择前 3 个结果
  python search_commits.py "最近的提交" --first 3

  # 自动选择所有结果
  python search_commits.py "最近的提交" --all

  # 只输出 commit IDs（用于管道）
  python search_commits.py "最近的提交" --all --output-ids

  # 指定时间范围
  python search_commits.py "UI改动" --since "2026-01-01"
  python search_commits.py "bug修复" --last-week
        '''
    )

    parser.add_argument('query', nargs='*', help='搜索查询（自然语言或关键词）')
    parser.add_argument('--auto', action='store_true', help='自动选择第一个结果')
    parser.add_argument('--first', type=int, metavar='N', help='自动选择前 N 个结果')
    parser.add_argument('--all', action='store_true', help='自动选择所有结果')
    parser.add_argument('--output-ids', action='store_true', help='只输出 commit IDs（每行一个）')
    parser.add_argument('--since', type=str, help='指定起始日期（YYYY-MM-DD）')
    parser.add_argument('--last-week', action='store_true', help='上周的提交')
    parser.add_argument('--last-month', action='store_true', help='上月的提交')
    parser.add_argument('--limit', type=int, default=20, help='最大返回数量（默认20）')
    parser.add_argument('--quiet', action='store_true', help='安静模式（不输出进度信息）')

    args = parser.parse_args()

    if not args.query and not args.last_week and not args.last_month:
        parser.print_help()
        sys.exit(1)

    query = " ".join(args.query) if args.query else ""

    # 加载配置
    config = load_config()

    # 确定时间范围
    since_date = None
    if args.since:
        try:
            since_date = datetime.fromisoformat(args.since)
        except ValueError:
            print(f"Error: 无效的日期格式: {args.since}", file=sys.stderr)
            sys.exit(1)
    elif args.last_week:
        now = datetime.now()
        since_date = now - timedelta(days=7)
        query = query or "上周的提交"
    elif args.last_month:
        now = datetime.now()
        since_date = now - timedelta(days=30)
        query = query or "上月的提交"
    else:
        since_date = parse_time_query(query)

    # 提取关键词（移除时间相关词汇）
    time_keywords = ["今天", "昨天", "最近", "这周", "上周", "上月", "today", "yesterday", "recent", "this week", "last week", "last month", "的", "提交", "更改", "commit"]
    search_keywords = query
    for keyword in time_keywords:
        search_keywords = search_keywords.replace(keyword, "")
    search_keywords = search_keywords.strip()

    # 搜索 commits
    if not args.quiet:
        print(f"正在搜索 commits: {query}...", file=sys.stderr)
    commits = search_commits(config, search_keywords, since_date, limit=args.limit)

    if not commits:
        if args.output_ids:
            # 输出为空（用于管道）
            pass
        else:
            print(json.dumps({
                "query": query,
                "found": 0,
                "commits": []
            }, ensure_ascii=False, indent=2))
        return

    # 应用自动选择逻辑
    selected_commits = commits
    if args.auto:
        selected_commits = commits[:1]
        if not args.quiet:
            print(f"自动选择第一个 commit: {selected_commits[0]['short_id']}", file=sys.stderr)
    elif args.first:
        selected_commits = commits[:args.first]
        if not args.quiet:
            print(f"自动选择前 {len(selected_commits)} 个 commits", file=sys.stderr)
    elif args.all:
        selected_commits = commits
        if not args.quiet:
            print(f"自动选择所有 {len(selected_commits)} 个 commits", file=sys.stderr)

    # 输出结果
    if args.output_ids:
        # 只输出 commit IDs（用于管道操作）
        for commit in selected_commits:
            print(commit['id'])
    else:
        # 格式化结果
        result = {
            "query": query,
            "found": len(commits),
            "selected": len(selected_commits),
            "commits": [format_commit_summary(c) for c in selected_commits]
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
