# 安装指南

## 前置要求

- Python 3.8 或更高版本
- pip (Python 包管理器)
- Claude Code CLI
- 访问公司内部 GitLab 的权限

## 快速安装

```bash
# 1. 复制 skill
cp -r unity-code-review ~/.claude/skills/

# 2. 安装依赖
pip install python-dotenv requests

# 3. 配置 GitLab（替换为实际值）
cat > ~/.claude/.env << 'EOF'
GITLAB_URL=https://gitlab.your-company.com
GITLAB_TOKEN=glpat-xxxxxxxxxxxxxxxxxxxx
GITLAB_PROJECT_ID=123
EOF

# 4. 测试
python ~/.claude/skills/unity-code-review/scripts/search_commits.py "test"
```

## 详细步骤

### 步骤 1: 复制 Skill 文件

**选项 A: 个人全局 Skill（推荐）**
```bash
mkdir -p ~/.claude/skills
cp -r unity-code-review ~/.claude/skills/
```

**选项 B: 项目本地 Skill**
```bash
mkdir -p .claude/skills
cp -r /path/to/unity-code-review .claude/skills/
```

### 步骤 2: 安装 Python 依赖

```bash
pip install python-dotenv requests
```

或使用 requirements.txt:
```bash
cd ~/.claude/skills/unity-code-review/scripts
pip install -r requirements.txt
```

### 步骤 3: 配置 GitLab

#### 创建 Personal Access Token

1. 登录 GitLab
2. Settings → Access Tokens
3. 创建 token，勾选权限：
   - `read_api`
   - `read_repository`
4. 复制生成的 token

#### 获取 Project ID

在 GitLab 项目页面顶部或 Settings → General 中查看

#### 创建配置文件

```bash
cat > ~/.claude/.env << 'EOF'
GITLAB_URL=https://gitlab.your-company.com
GITLAB_TOKEN=your_token_here
GITLAB_PROJECT_ID=123
EOF
```

### 步骤 4: 验证安装

```bash
# 测试依赖
python -c "import dotenv, requests; print('依赖已安装')"

# 测试脚本
python ~/.claude/skills/unity-code-review/scripts/search_commits.py "test"

# 在 Claude Code 中测试
claude-code
/unity-code-review 最近的提交
```

## 配置说明

### 环境变量

| 变量 | 说明 |
|------|------|
| GITLAB_URL | GitLab 服务器地址（含 https://） |
| GITLAB_TOKEN | Personal Access Token |
| GITLAB_PROJECT_ID | 项目 ID |

### 配置文件位置

按优先级查找：
1. `./env`（当前目录）
2. `~/.claude/.env`（全局）
3. `~/.claude/skills/unity-code-review/.env`（Skill 目录）

## 故障排除

### 找不到 skill
```bash
ls ~/.claude/skills/unity-code-review/SKILL.md
chmod -R 755 ~/.claude/skills/unity-code-review/
```

### Python 模块未找到
```bash
pip install --upgrade python-dotenv requests
```

### GitLab 连接失败
```bash
# 测试 token
curl -H "PRIVATE-TOKEN: your-token" \
  "https://gitlab.your-company.com/api/v4/user"
```

### 权限错误
```bash
chmod +x ~/.claude/skills/unity-code-review/scripts/*.py
```

## 卸载

```bash
rm -rf ~/.claude/skills/unity-code-review
```

## 需要帮助？

- [README.md](../README.md) - 完整文档
- [QUICKSTART.md](../QUICKSTART.md) - 快速开始
- [UNITY_GUIDELINES.md](UNITY_GUIDELINES.md) - 审查规则
