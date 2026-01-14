# Unity Code Review - 快速开始指南

## 5 分钟快速设置

### 步骤 1: 复制 Skill 文件
```bash
# 复制到 Claude 个人 skills 目录
mkdir -p ~/.claude/skills
cp -r unity-code-review ~/.claude/skills/
```

### 步骤 2: 安装依赖
```bash
pip install python-dotenv requests
```

### 步骤 3: 配置 GitLab

创建 `~/.claude/.env` 文件：
```bash
cat > ~/.claude/.env << 'EOF'
GITLAB_URL=https://gitlab.your-company.com
GITLAB_TOKEN=glpat-xxxxxxxxxxxxxxxxxxxx
GITLAB_PROJECT_ID=123
EOF
```

**获取配置信息：**
- **GITLAB_URL**: 你的 GitLab 服务器地址
- **GITLAB_TOKEN**: Settings → Access Tokens → 创建 token（需要 `read_api` 和 `read_repository` 权限）
- **GITLAB_PROJECT_ID**: 项目页面顶部或 Settings → General 中查看

### 步骤 4: 测试脚本

```bash
# 测试获取 commit
python ~/.claude/skills/unity-code-review/scripts/get_commit.py <commit-sha>

# 测试搜索
python ~/.claude/skills/unity-code-review/scripts/search_commits.py "最近的提交"
```

### 步骤 5: 在 Claude Code 中使用

```bash
# 启动 Claude Code
claude-code

# 使用 skill
/unity-code-review abc123def
/unity-code-review 最近的提交
```

## 第一次使用示例

### 示例 1: 审查最新提交

```
You: /unity-code-review 最近的提交

Claude: 正在搜索 commits...
找到 5 个最近的 commits:
1. abc123 - 修复玩家移动 bug (2026-01-11)
2. def456 - 添加敌人 AI (2026-01-10)
3. ghi789 - 优化 UI 性能 (2026-01-10)
...

请选择要审查的 commit (输入序号):

You: 1

Claude: [生成详细审查报告]
```

### 示例 2: 直接审查特定 commit

```
You: /unity-code-review abc123def456

Claude: 正在获取 commit abc123def456 的信息...

# Unity Code Review Report

## Commit 信息
- **Commit ID**: abc123def456
- **作者**: 张三
- **时间**: 2026-01-11 14:30:00
...
```

## 常见使用场景

### 场景 1: 每日代码审查
```bash
/unity-code-review 今天的提交
```

### 场景 2: 功能审查
```bash
/unity-code-review 关于战斗系统的提交
```

### 场景 3: 性能优化审查
```bash
/unity-code-review abc123 重点检查性能
```

### 场景 4: 周报
```bash
/unity-code-review 本周的所有提交
```

## 检查清单

在使用前确认：

- [ ] Skill 文件已复制到 `~/.claude/skills/unity-code-review/`
- [ ] Python 依赖已安装 (`python-dotenv`, `requests`)
- [ ] `.env` 文件已创建并配置正确
- [ ] GitLab token 有正确权限
- [ ] 能访问公司 GitLab 服务器
- [ ] Python 3.8+ 已安装

## 验证安装

运行以下命令验证：

```bash
# 1. 检查 skill 文件
ls ~/.claude/skills/unity-code-review/SKILL.md

# 2. 检查 Python 依赖
python -c "import dotenv; import requests; print('依赖已安装')"

# 3. 检查配置文件
cat ~/.claude/.env

# 4. 测试 GitLab 连接
python ~/.claude/skills/unity-code-review/scripts/search_commits.py "test"
```

## 故障排除

### 问题：Skill 不出现在菜单中
**解决**：确认文件路径正确，重启 Claude Code

### 问题：脚本运行失败
**解决**：检查 Python 版本 (`python --version`)，应为 3.8+

### 问题：连接 GitLab 失败
**解决**：
1. 测试网络：`curl https://gitlab.your-company.com`
2. 验证 token：在 GitLab 网页端测试
3. 检查防火墙/VPN 设置

## 下一步

- 阅读完整文档：[README.md](README.md)
- 了解审查规则：[UNITY_GUIDELINES.md](unity-code-review/UNITY_GUIDELINES.md)
- 查看检查清单：[PERFORMANCE_CHECKLIST.md](unity-code-review/PERFORMANCE_CHECKLIST.md)

## 需要帮助？

- 查看详细文档
- 检查 GitLab API 文档
- 提交 Issue 反馈问题
