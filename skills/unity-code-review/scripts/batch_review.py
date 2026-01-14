#!/usr/bin/env python3
"""
批量审查 GitLab commits
支持多种输入方式：commit IDs、搜索查询、时间范围等
"""
import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

# 添加脚本目录到 Python 路径
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))


def run_command(cmd: List[str], quiet: bool = False) -> Optional[Dict[str, Any]]:
    """运行命令并返回 JSON 结果"""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            cwd=script_dir
        )

        # 解析 JSON 输出
        if result.stdout.strip():
            return json.loads(result.stdout)
        return None
    except subprocess.CalledProcessError as e:
        if not quiet:
            print(f"Error: 命令执行失败: {' '.join(cmd)}", file=sys.stderr)
            if e.stderr:
                print(e.stderr, file=sys.stderr)
        return None
    except json.JSONDecodeError as e:
        if not quiet:
            print(f"Error: 解析 JSON 失败: {e}", file=sys.stderr)
        return None


def get_commits_by_ids(commit_ids: List[str], quiet: bool = False) -> List[Dict[str, Any]]:
    """通过 commit IDs 获取 commits"""
    cmd = ["python3", "get_commit.py"] + commit_ids
    if quiet:
        cmd.append("--quiet")

    result = run_command(cmd, quiet)
    if not result:
        return []

    # 处理批量和单个结果
    if "commits" in result:
        return result["commits"]
    else:
        return [result]


def search_and_get_commits(
    query: str,
    auto: bool = False,
    first: Optional[int] = None,
    all_commits: bool = False,
    last_week: bool = False,
    last_month: bool = False,
    since: Optional[str] = None,
    limit: int = 20,
    quiet: bool = False
) -> List[str]:
    """搜索 commits 并返回 commit IDs"""
    cmd = ["python3", "search_commits.py"]

    if query:
        cmd.extend(query.split())

    if auto:
        cmd.append("--auto")
    elif first:
        cmd.extend(["--first", str(first)])
    elif all_commits:
        cmd.append("--all")

    if last_week:
        cmd.append("--last-week")
    if last_month:
        cmd.append("--last-month")
    if since:
        cmd.extend(["--since", since])

    cmd.extend(["--limit", str(limit)])
    cmd.append("--output-ids")

    if quiet:
        cmd.append("--quiet")

    result = subprocess.run(cmd, capture_output=True, text=True, cwd=script_dir)

    if result.returncode != 0:
        return []

    # 从输出中提取 commit IDs
    commit_ids = [line.strip() for line in result.stdout.split('\n') if line.strip()]
    return commit_ids


def generate_batch_report(commits: List[Dict[str, Any]], summary: Dict[str, Any]) -> str:
    """生成批量审查报告"""
    report = []

    report.append("# Unity 批量代码审查报告")
    report.append("")
    report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("")

    # 摘要信息
    report.append("## 审查摘要")
    report.append(f"- 审查 Commits 数: {summary.get('total', 0)}")
    report.append(f"- 成功处理: {summary.get('success', 0)}")
    report.append(f"- 失败: {summary.get('failed', 0)}")

    if summary.get('query'):
        report.append(f"- 搜索查询: {summary['query']}")

    report.append("")

    # 统计所有 commits 的变更
    total_files = 0
    total_additions = 0
    total_deletions = 0
    all_authors = set()

    for commit in commits:
        stats = commit.get('stats', {})
        total_files += stats.get('files_changed', 0)
        total_additions += stats.get('additions', 0)
        total_deletions += stats.get('deletions', 0)
        all_authors.add(commit.get('author_name', 'Unknown'))

    report.append("## 代码变更统计")
    report.append(f"- 修改文件总数: {total_files}")
    report.append(f"- 新增行数: +{total_additions}")
    report.append(f"- 删除行数: -{total_deletions}")
    report.append(f"- 涉及作者: {len(all_authors)} 人")
    report.append("")

    # 列出所有 commits
    report.append("## Commits 列表")
    report.append("")
    for i, commit in enumerate(commits, 1):
        report.append(f"### {i}. {commit.get('title', 'No title')}")
        report.append(f"- **Commit ID**: `{commit.get('short_id', commit.get('id', 'N/A'))}`")
        report.append(f"- **作者**: {commit.get('author_name', 'Unknown')}")
        report.append(f"- **时间**: {commit.get('authored_date', 'N/A')}")

        stats = commit.get('stats', {})
        if stats:
            report.append(f"- **变更**: {stats.get('files_changed', 0)} 文件, "
                        f"+{stats.get('additions', 0)}/-{stats.get('deletions', 0)}")

        if commit.get('web_url'):
            report.append(f"- **链接**: {commit['web_url']}")

        report.append("")

    # 建议下一步
    report.append("## 下一步操作")
    report.append("")
    report.append("此报告列出了所有匹配的 commits。要进行详细的代码审查，请执行:")
    report.append("")
    report.append("```bash")
    for commit in commits:
        commit_id = commit.get('short_id', commit.get('id', ''))
        if commit_id:
            report.append(f"# 审查: {commit.get('title', 'No title')}")
            report.append(f"claude /unity-code-review {commit_id}")
            report.append("")
    report.append("```")
    report.append("")

    report.append("或者使用 Claude Code 进行批量自动审查:")
    report.append("```bash")
    commit_ids = [c.get('short_id', c.get('id', '')) for c in commits if c.get('short_id') or c.get('id')]
    if commit_ids:
        report.append(f"claude /unity-code-review {','.join(commit_ids[:5])}")
    report.append("```")

    return '\n'.join(report)


def save_report(report: str, output_file: Optional[str] = None) -> str:
    """保存报告到文件"""
    if not output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f"batch_review_{timestamp}.md"

    # 确保 reviews 目录存在
    reviews_dir = Path.cwd() / "reviews"
    reviews_dir.mkdir(exist_ok=True)

    output_path = reviews_dir / output_file

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)

    return str(output_path)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description='批量审查 Unity 代码提交',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 批量审查多个 commits（逗号分隔）
  python batch_review.py --commits abc123,def456,ghi789

  # 批量审查多个 commits（空格分隔）
  python batch_review.py --commits abc123 def456 ghi789

  # 从文件读取 commit 列表
  python batch_review.py --from-file commits.txt

  # 从标准输入读取
  git log --format=%H --since="1 week ago" | python batch_review.py --from-stdin

  # 搜索并自动审查第一个
  python batch_review.py --search "最近的提交" --auto

  # 搜索并自动审查前 3 个
  python batch_review.py --search "UI改动" --first 3

  # 搜索并自动审查所有
  python batch_review.py --search "bug修复" --all

  # 审查上周所有提交
  python batch_review.py --last-week --all

  # 审查指定日期范围的提交
  python batch_review.py --since "2026-01-01" --all
        '''
    )

    # 输入方式
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument('--commits', nargs='+', help='Commit SHA(s)，可以是单个或多个')
    input_group.add_argument('--from-file', type=str, help='从文件读取 commit 列表')
    input_group.add_argument('--from-stdin', action='store_true', help='从标准输入读取 commit 列表')
    input_group.add_argument('--search', type=str, help='搜索查询（自然语言或关键词）')
    input_group.add_argument('--last-week', action='store_true', help='上周的提交')
    input_group.add_argument('--last-month', action='store_true', help='上月的提交')

    # 自动选择参数（仅用于搜索模式）
    parser.add_argument('--auto', action='store_true', help='自动选择第一个结果')
    parser.add_argument('--first', type=int, metavar='N', help='自动选择前 N 个结果')
    parser.add_argument('--all', action='store_true', help='自动选择所有结果')

    # 时间范围（用于搜索）
    parser.add_argument('--since', type=str, help='指定起始日期（YYYY-MM-DD）')
    parser.add_argument('--limit', type=int, default=20, help='搜索最大返回数量（默认20）')

    # 输出选项
    parser.add_argument('--output', '-o', type=str, help='输出报告文件名')
    parser.add_argument('--json', action='store_true', help='输出 JSON 格式')
    parser.add_argument('--quiet', action='store_true', help='安静模式')

    args = parser.parse_args()

    # 收集 commit IDs
    commit_ids = []
    search_query = None

    if args.commits:
        # 从命令行参数
        for commit_arg in args.commits:
            if ',' in commit_arg:
                commit_ids.extend([c.strip() for c in commit_arg.split(',') if c.strip()])
            else:
                commit_ids.append(commit_arg.strip())

    elif args.from_file:
        # 从文件读取
        try:
            with open(args.from_file, 'r') as f:
                commit_ids = [line.strip() for line in f if line.strip()]
        except Exception as e:
            print(f"Error: 读取文件失败: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.from_stdin:
        # 从标准输入读取
        try:
            commit_ids = [line.strip() for line in sys.stdin if line.strip()]
        except Exception as e:
            print(f"Error: 读取标准输入失败: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.search or args.last_week or args.last_month:
        # 搜索模式
        if not args.quiet:
            print("正在搜索 commits...", file=sys.stderr)

        commit_ids = search_and_get_commits(
            query=args.search or "",
            auto=args.auto,
            first=args.first,
            all_commits=args.all,
            last_week=args.last_week,
            last_month=args.last_month,
            since=args.since,
            limit=args.limit,
            quiet=args.quiet
        )

        search_query = args.search or ("上周的提交" if args.last_week else "上月的提交")

    if not commit_ids:
        print("Error: 没有找到要审查的 commits", file=sys.stderr)
        sys.exit(1)

    # 获取所有 commits 的详细信息
    if not args.quiet:
        print(f"正在获取 {len(commit_ids)} 个 commits 的详细信息...", file=sys.stderr)

    commits = get_commits_by_ids(commit_ids, args.quiet)

    if not commits:
        print("Error: 无法获取 commits 信息", file=sys.stderr)
        sys.exit(1)

    # 生成摘要信息
    summary = {
        "total": len(commit_ids),
        "success": len(commits),
        "failed": len(commit_ids) - len(commits),
        "query": search_query
    }

    # 输出结果
    if args.json:
        # JSON 格式
        output = {
            "summary": summary,
            "commits": commits
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        # Markdown 报告
        report = generate_batch_report(commits, summary)

        # 保存到文件
        output_path = save_report(report, args.output)

        if not args.quiet:
            print(f"\n批量审查报告已保存到: {output_path}", file=sys.stderr)
            print("\n--- 报告预览 ---", file=sys.stderr)

        # 打印报告
        print(report)


if __name__ == "__main__":
    main()
