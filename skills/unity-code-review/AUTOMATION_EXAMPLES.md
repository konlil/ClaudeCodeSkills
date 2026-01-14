# Unity Code Review - 自动化使用示例

本文档展示如何使用 Unity Code Review Skill 的自动化功能，实现无人值守的代码审查。

## 目录

1. [单个 Commit 审查](#单个-commit-审查)
2. [批量 Commits 审查](#批量-commits-审查)
3. [自然语言搜索 + 自动化](#自然语言搜索--自动化)
4. [时间范围批量审查](#时间范围批量审查)
5. [CI/CD 集成](#cicd-集成)
6. [高级管道操作](#高级管道操作)

## 单个 Commit 审查

### 基础用法

```bash
# 在项目目录中
cd /path/to/your/unity/project

# 审查单个 commit（完全自动，无需交互）
claude /unity-code-review abc123def456
```

**执行过程：**
1. Claude Code 自动调用 `get_commit.py abc123def456`
2. 获取 commit 信息和代码变更
3. 执行 Unity 代码审查
4. 生成并显示审查报告

**完全自动化：✅ 无需任何人工交互**

## 批量 Commits 审查

### 方式 1: 逗号分隔

```bash
# 批量审查 3 个 commits
claude /unity-code-review abc123,def456,ghi789
```

**执行过程：**
1. 解析参数：`abc123,def456,ghi789`
2. 批量调用 `get_commit.py abc123 def456 ghi789`
3. 并行获取所有 commits 的信息
4. 依次执行审查
5. 生成综合审查报告

**完全自动化：✅ 无需任何人工交互**

### 方式 2: 空格分隔（需要引号）

```bash
# 使用引号包裹空格分隔的 commit IDs
claude /unity-code-review "abc123 def456 ghi789"
```

### 方式 3: 从文件读取

```bash
# 准备 commit 列表
cat > commits.txt <<EOF
abc123def456
789ghi012jkl
345mno678pqr
EOF

# 批量审查
python unity-code-review/scripts/batch_review.py --from-file commits.txt
```

**完全自动化：✅ 无需任何人工交互**

## 自然语言搜索 + 自动化

### 自动选择第一个结果

```bash
# 搜索"最近的提交"并自动选择第一个
claude /unity-code-review 最近的提交 --auto
```

**执行过程：**
1. 调用 `search_commits.py "最近的提交" --auto`
2. 搜索匹配的 commits
3. **自动选择**第一个结果（无需人工选择）
4. 获取该 commit 的详细信息
5. 执行审查并生成报告

**完全自动化：✅ 使用 --auto 参数后无需交互**

### 自动选择前 N 个结果

```bash
# 搜索并自动审查前 3 个 commits
claude /unity-code-review 昨天的更改 --first 3
```

**执行过程：**
1. 搜索"昨天的更改"
2. **自动选择**前 3 个结果
3. 批量获取这 3 个 commits 的信息
4. 批量审查
5. 生成综合报告

**完全自动化：✅ 使用 --first N 参数后无需交互**

### 自动选择所有结果

```bash
# 搜索并自动审查所有匹配的 commits
claude /unity-code-review 关于UI的改动 --all
```

**执行过程：**
1. 搜索"关于UI的改动"
2. **自动选择**所有匹配结果（可能是 5-20 个）
3. 批量获取所有 commits 的信息
4. 批量审查
5. 生成综合报告

**完全自动化：✅ 使用 --all 参数后无需交互**

## 时间范围批量审查

### 上周所有提交

```bash
# 自动审查上周所有提交
claude /unity-code-review --last-week --all
```

**执行过程：**
1. 计算上周的时间范围
2. 搜索该时间范围内的所有 commits
3. **自动选择**所有结果
4. 批量审查
5. 生成综合报告（包含本周代码质量摘要）

**完全自动化：✅ 无需任何人工交互**

**适用场景：**
- 周报生成
- 每周代码质量回顾
- 团队代码质量监控

### 上月所有提交

```bash
# 自动审查上月所有提交
claude /unity-code-review --last-month --all
```

**适用场景：**
- 月报生成
- Sprint 回顾
- 月度代码质量分析

### 指定日期范围

```bash
# 审查 2026-01-01 之后的所有提交
claude /unity-code-review --since 2026-01-01 --all
```

**适用场景：**
- 版本发布前的代码审查
- 特定时期的代码分析
- Release 分支审查

## CI/CD 集成

### GitLab CI 示例

在 `.gitlab-ci.yml` 中添加：

```yaml
# 自动代码审查阶段
code-review:
  stage: review
  image: python:3.9
  before_script:
    - pip install python-dotenv requests
  script:
    # 审查本次 MR 的所有 commits
    - cd unity-code-review/scripts
    - python batch_review.py --commits $CI_COMMIT_SHA --json > review_result.json
    # 检查是否有严重问题
    - python check_critical_issues.py review_result.json
  artifacts:
    paths:
      - reviews/
    reports:
      codequality: review_result.json
  only:
    - merge_requests
```

**完全自动化：✅ MR 创建后自动执行，无需人工干预**

### GitHub Actions 示例

在 `.github/workflows/code-review.yml` 中添加：

```yaml
name: Unity Code Review

on:
  pull_request:
    types: [opened, synchronize]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.9'

      - name: Install dependencies
        run: |
          pip install python-dotenv requests

      - name: Run batch review
        env:
          GITLAB_URL: ${{ secrets.GITLAB_URL }}
          GITLAB_TOKEN: ${{ secrets.GITLAB_TOKEN }}
          GITLAB_PROJECT_ID: ${{ secrets.GITLAB_PROJECT_ID }}
        run: |
          cd unity-code-review/scripts
          python batch_review.py --commits ${{ github.event.pull_request.head.sha }} --json > review_result.json

      - name: Upload review report
        uses: actions/upload-artifact@v3
        with:
          name: code-review-report
          path: reviews/

      - name: Comment on PR
        uses: actions/github-script@v6
        with:
          script: |
            const fs = require('fs');
            const report = fs.readFileSync('unity-code-review/scripts/review_result.json', 'utf8');
            const data = JSON.parse(report);

            let comment = '## Unity Code Review Report\n\n';
            comment += `- Total commits: ${data.summary.total}\n`;
            comment += `- Critical issues: ${data.summary.critical || 0}\n`;
            comment += `- Warnings: ${data.summary.warnings || 0}\n`;

            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: comment
            });
```

**完全自动化：✅ PR 创建后自动审查并评论结果**

## 高级管道操作

### 与 Git 命令结合

#### 审查最近 5 个 commits

```bash
# 获取最近 5 个 commit IDs 并依次审查
git log -5 --format=%H | while read commit; do
  claude /unity-code-review $commit
done
```

#### 批量审查（更高效）

```bash
# 获取最近 5 个 commits 并批量审查
commits=$(git log -5 --format=%H | tr '\n' ',')
claude /unity-code-review ${commits%,}
```

**完全自动化：✅ 无需任何人工交互**

### 审查特定分支

```bash
# 审查 feature 分支相对于 main 的所有 commits
git log main..feature-branch --format=%H | python unity-code-review/scripts/batch_review.py --from-stdin
```

**完全自动化：✅ 无需任何人工交互**

### 审查特定作者的提交

```bash
# 审查张三在上周的所有提交
git log --author="张三" --since="1 week ago" --format=%H | python unity-code-review/scripts/batch_review.py --from-stdin
```

**完全自动化：✅ 无需任何人工交互**

### 只输出 commit IDs（用于后续处理）

```bash
# 搜索并只输出 commit IDs
python unity-code-review/scripts/search_commits.py "UI改动" --all --output-ids > ui_commits.txt

# 然后批量审查
python unity-code-review/scripts/batch_review.py --from-file ui_commits.txt
```

**完全自动化：✅ 无需任何人工交互**

## 定时任务示例

### Cron 定时审查

```bash
# 添加到 crontab -e
# 每周一早上 9 点自动审查上周的所有提交
0 9 * * 1 cd /path/to/project && claude /unity-code-review --last-week --all >> weekly_review.log 2>&1

# 每天早上 8 点审查昨天的提交
0 8 * * * cd /path/to/project && claude /unity-code-review 昨天的提交 --all >> daily_review.log 2>&1
```

**完全自动化：✅ 定时自动执行，无需人工干预**

## 自动化参数总结

| 参数 | 功能 | 是否完全自动化 |
|------|------|----------------|
| 无参数 | 手动选择 | ❌ 需要人工选择 |
| `--auto` | 自动选择第一个 | ✅ 完全自动 |
| `--first N` | 自动选择前 N 个 | ✅ 完全自动 |
| `--all` | 自动选择所有 | ✅ 完全自动 |
| `--last-week` | 上周所有提交 | ✅ 完全自动（配合 --all） |
| `--last-month` | 上月所有提交 | ✅ 完全自动（配合 --all） |
| `--since DATE` | 指定日期后的提交 | ✅ 完全自动（配合 --all） |

## 最佳实践

### 1. 日常使用

```bash
# 每天早上查看昨天的代码变更
claude /unity-code-review 昨天的提交 --auto
```

### 2. 代码审查会议前

```bash
# 审查本周所有提交，准备会议材料
claude /unity-code-review --last-week --all > weekly_review.md
```

### 3. Release 前检查

```bash
# 审查 release 分支的所有 commits
git log main..release/v1.0 --format=%H | python unity-code-review/scripts/batch_review.py --from-stdin
```

### 4. 新人代码审查

```bash
# 审查新人（张三）的所有提交
git log --author="张三" --format=%H | head -20 | python unity-code-review/scripts/batch_review.py --from-stdin
```

## 故障排除

### 问题：搜索没有返回结果

```bash
# 增加搜索范围
claude /unity-code-review --last-month --all
```

### 问题：批量审查太慢

```bash
# 使用快速模式（仅严重问题）
claude /unity-code-review --last-week --all --depth quick
```

### 问题：想要 JSON 格式的结果

```bash
# 使用 batch_review.py 并指定 --json
python unity-code-review/scripts/batch_review.py --last-week --all --json
```

## 总结

所有带自动化参数的命令都支持**完全无人值守**执行：

- ✅ `--auto`: 自动选择第一个
- ✅ `--first N`: 自动选择前 N 个
- ✅ `--all`: 自动选择所有
- ✅ 批量 commit IDs: `abc123,def456,ghi789`
- ✅ 时间范围: `--last-week`, `--last-month`, `--since DATE`

这些功能可以：
- 集成到 CI/CD 流程
- 设置为定时任务
- 用于脚本自动化
- 无需任何人工交互

**现在你可以在项目目录中执行 `claude /unity-code-review [参数]` 实现完全自动化的代码审查！** 🎉
