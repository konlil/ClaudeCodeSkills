# Unity Code Review - Claude Code Skill

一个强大的 Claude Code skill，用于自动审查 Unity 项目在 GitLab 上的代码提交。支持通过 commit ID 或自然语言查询来执行全面的代码审查，并生成结构化的审查报告。

## 特性

- 🔍 **智能搜索**：支持 commit ID 或自然语言查询（如"最近的提交"、"昨天关于 UI 的改动"）
- 🤖 **完全自动化**：支持 `--auto`、`--first N`、`--all` 参数，无需人工交互
- 📦 **批量处理**：支持批量审查多个 commits，生成综合报告
- 🎮 **Unity 专项优化**：针对 Unity 2022.3+ 的性能、内存、最佳实践进行深度检查
- 📊 **结构化报告**：生成包含严重问题、警告、建议和优秀实践的详细报告
- 🔗 **GitLab 集成**：直接从公司内部 GitLab 获取 commit 信息和代码变更
- ⚡ **性能分析**：自动检测常见性能问题（如 Update 中的 Find、未缓存的 GetComponent 等）
- 💾 **内存检查**：识别内存泄漏风险（事件未取消订阅、资源未释放等）
- 🔄 **CI/CD 集成**：可集成到 GitLab CI 或 GitHub Actions 实现自动化审查

## 安装

### 1. 复制 Skill 到 Claude 目录

**方式 A: 个人 Skill（所有项目可用）**
```bash
cp -r unity-code-review ~/.claude/skills/
```

**方式 B: 项目 Skill（仅当前项目）**
```bash
cp -r unity-code-review /path/to/your/unity/project/.claude/skills/
```

### 2. 安装 Python 依赖

```bash
cd unity-code-review/scripts
pip install python-dotenv requests
```

或使用 requirements.txt（如果提供）：
```bash
pip install -r requirements.txt
```

### 3. 配置 GitLab 访问

创建 `.env` 文件（在以下任一位置）：
- `~/.claude/.env`（全局配置）
- `/path/to/your/unity/project/.env`（项目配置）
- `unity-code-review/.env`（Skill 配置）

内容如下：
```env
GITLAB_URL=https://gitlab.your-company.com
GITLAB_TOKEN=your_personal_access_token_here
GITLAB_PROJECT_ID=123
```

#### 如何获取 GitLab Personal Access Token

1. 登录你的 GitLab
2. 进入 **Settings** → **Access Tokens**
3. 创建新 token，勾选权限：
   - `read_api`
   - `read_repository`
4. 复制生成的 token 到 `.env` 文件

#### 如何获取 Project ID

- 在 GitLab 项目页面的顶部可以看到 Project ID
- 或者在项目 Settings → General 中查看

## 使用方法

### 基础用法

#### 1. 审查特定 Commit
```bash
/unity-code-review abc123def456
```

#### 2. 批量审查多个 Commits（自动化）
```bash
# 逗号分隔
/unity-code-review abc123,def456,ghi789

# 空格分隔（需要引号）
/unity-code-review "abc123 def456 ghi789"
```

#### 3. 自然语言搜索 + 自动化
```bash
# 自动选择第一个结果（无需人工交互）
/unity-code-review 最近的提交 --auto

# 自动选择前 3 个
/unity-code-review 昨天的更改 --first 3

# 自动选择所有搜索结果
/unity-code-review 关于UI的改动 --all

# 上周所有提交（完全自动）
/unity-code-review --last-week --all

# 指定日期范围（完全自动）
/unity-code-review --since 2026-01-01 --all
```

### 无人值守自动化执行

所有带 `--auto`、`--first N`、`--all` 参数的命令都支持**完全自动化**，无需人工交互：

```bash
# 自动审查最近的提交
cd /path/to/your/unity/project
claude /unity-code-review 最近的提交 --auto

# 自动审查上周所有提交
claude /unity-code-review --last-week --all

# 批量审查多个 commits
claude /unity-code-review abc123,def456,ghi789
```

这些命令可以集成到 CI/CD 流程中，实现自动化代码审查。

### 工作流程

当你使用这个 skill 时，Claude Code 会：

1. **获取 Commit 信息**
   - 如果是 commit ID，直接获取该 commit
   - 如果是自然语言，搜索相关 commits 并让你选择

2. **分析代码变更**
   - 提取所有修改的文件
   - 分析代码 diff
   - 应用 Unity 专项检查规则

3. **生成审查报告**
   - ⛔ 严重问题（Critical）：必须修复
   - ⚠️ 警告（Warning）：建议修复
   - 💡 建议（Suggestion）：优化建议
   - ✅ 优秀实践（Good Practice）：值得表扬

### 示例输出

```markdown
# Unity Code Review Report

## Commit 信息
- **Commit ID**: `a1b2c3d4`
- **作者**: 张三
- **时间**: 2026-01-11 14:30:00
- **消息**: 实现角色移动系统

## 变更摘要
- 修改文件数: 5
- 新增行数: +120
- 删除行数: -45

## 审查结果

### ⛔ 严重问题 (Critical)
1. **PlayerController.cs:45** - 在 Update 中使用 Find
   ```csharp
   void Update() {
       GameObject player = GameObject.Find("Player");
   }
   ```
   **建议**: 在 Awake/Start 中缓存引用

### ⚠️ 警告 (Warning)
1. **InputManager.cs:23** - 频繁的字符串拼接
   **建议**: 使用 StringBuilder 或字符串插值

### 💡 建议 (Suggestion)
1. **PlayerController.cs:67** - 可以使用对象池
   **建议**: 对频繁创建的子弹对象使用对象池

### ✅ 优秀实践 (Good Practice)
1. 正确使用了 SerializeField 和私有字段
2. 事件订阅在 OnDestroy 中正确取消

## 性能评估
- **总体评分**: 7/10
- **性能影响**: 中等
```

## 报告保存

**所有审查报告都会自动保存为 markdown 文件！**

### 保存位置
报告保存在 `reviews/` 目录下，文件名根据输入类型自动生成：

**Commit ID 审查：**
```
reviews/review_abc123d_20260114.md
```
- 使用 commit ID 的前 7 位
- 添加日期后缀（YYYYMMDD 格式）

**自然语言查询：**
```
reviews/review_latest-commit_20260114.md
```
- 自然语言会被转换为文件名安全的格式

**批量审查：**
```
reviews/review_batch_3commits_20260114.md
```
- 显示审查的 commit 数量

**本地工程分析：**
```
reviews/review_local_full-project_20260114.md
reviews/review_local_Assets-Scripts-Combat_20260114.md
```
- 包含分析的路径描述

### 使用示例

```bash
# 审查 commit
/unity-code-review abc123def

# 执行完成后会显示：
# ✅ 审查报告已保存: reviews/review_abc123d_20260114.md
```

所有报告都可以在 `reviews/` 目录中找到，方便后续查看和分享。

## 审查规则

这个 skill 会检查以下内容：

### 性能问题
- Update/FixedUpdate/LateUpdate 中的高开销操作
- 未缓存的 GetComponent 调用
- Find/FindObjectOfType 在循环中使用
- 字符串拼接未优化
- 频繁的内存分配
- 协程使用不当

### 内存管理
- 对象池使用情况
- 资源加载和卸载配对
- 事件订阅泄漏
- 大型数组/集合管理

### Unity 最佳实践
- MonoBehaviour 生命周期使用
- SerializeField 使用规范
- Unity 序列化系统
- ScriptableObject 使用
- Prefab 引用处理

### 代码质量
- 命名规范（Unity C# 风格）
- 代码复用性
- 单一职责原则
- 注释质量
- 错误处理

### Unity 2022.3+ 特性
- 新 Input System
- URP/HDRP 使用
- Job System 和 Burst
- Netcode for GameObjects

详细规则请参考：
- [UNITY_GUIDELINES.md](unity-code-review/UNITY_GUIDELINES.md)
- [PERFORMANCE_CHECKLIST.md](unity-code-review/PERFORMANCE_CHECKLIST.md)

## 项目结构

```
unity-code-review/
├── SKILL.md                      # Skill 主配置和提示词
├── UNITY_GUIDELINES.md           # Unity 代码审查详细规则
├── PERFORMANCE_CHECKLIST.md      # 性能检查清单
├── scripts/
│   ├── get_commit.py            # 获取 commit 信息脚本
│   └── search_commits.py        # 搜索 commits 脚本
└── README.md                     # 本文件
```

## 高级用法

### 自动化批量审查

#### 方式 1: 直接指定多个 Commits
```bash
# 批量审查 3 个 commits（完全自动，无需交互）
/unity-code-review abc123,def456,ghi789
```

#### 方式 2: 搜索 + 自动选择
```bash
# 自动选择第一个匹配的 commit
/unity-code-review 最近的提交 --auto

# 自动选择前 5 个匹配的 commits
/unity-code-review 本周的改动 --first 5

# 自动选择所有匹配的 commits
/unity-code-review UI相关 --all
```

#### 方式 3: 时间范围批量审查
```bash
# 上周所有提交
/unity-code-review --last-week --all

# 上月所有提交
/unity-code-review --last-month --all

# 指定日期之后的所有提交
/unity-code-review --since 2026-01-01 --all
```

#### 方式 4: 结合 Git 命令
```bash
# 获取最近 5 个 commit 并审查
git log -5 --format=%H | xargs -I {} claude /unity-code-review {}

# 审查某个分支的所有 commits
git log feature-branch --format=%H | head -10 | xargs -I {} claude /unity-code-review {}
```

### CI/CD 集成示例

将自动化审查集成到 CI/CD 流程：

#### GitLab CI 示例
```yaml
unity-code-review:
  stage: review
  script:
    - cd unity-code-review/scripts
    - pip install -r requirements.txt
    # 自动审查本次 MR 的所有 commits
    - python batch_review.py --commits $CI_COMMIT_SHA --json
  only:
    - merge_requests
```

#### GitHub Actions 示例
```yaml
name: Unity Code Review

on: [pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Install dependencies
        run: pip install -r unity-code-review/scripts/requirements.txt
      - name: Run batch review
        run: |
          cd unity-code-review/scripts
          python batch_review.py --commits ${{ github.event.pull_request.head.sha }} --json
```

### 批量审查（使用 batch_review.py）

对于大量 commits 的审查，使用专门的批量审查脚本：

```bash
# 批量审查并生成综合报告
python unity-code-review/scripts/batch_review.py --commits abc123,def456,ghi789

# 搜索并批量审查
python unity-code-review/scripts/batch_review.py --search "UI改动" --all

# 从文件读取 commit 列表
echo -e "abc123\ndef456\nghi789" > commits.txt
python unity-code-review/scripts/batch_review.py --from-file commits.txt

# 从 git log 管道读取
git log --since="1 week ago" --format=%H | python unity-code-review/scripts/batch_review.py --from-stdin

# 输出 JSON 格式（便于解析）
python unity-code-review/scripts/batch_review.py --last-week --all --json
```

审查多个 commits：
```bash
/unity-code-review 本周所有提交
```

Claude 会列出所有匹配的 commits，你可以选择：
- 单个审查
- 批量审查（使用 --auto, --first, --all 自动选择）
- 对比审查

### 自定义审查规则

你可以在审查时添加特定要求：
```bash
/unity-code-review abc123 重点关注性能问题
/unity-code-review abc123 只检查内存泄漏
```

## 故障排除

### 问题：无法连接到 GitLab

**解决方案：**
1. 检查 `GITLAB_URL` 是否正确（包括 https://）
2. 检查网络连接
3. 验证 GitLab 服务器是否可访问

### 问题：Token 权限不足

**解决方案：**
1. 确保 Personal Access Token 包含 `read_api` 和 `read_repository` 权限
2. 检查 token 是否过期
3. 验证你有访问该项目的权限

### 问题：找不到 commit

**解决方案：**
1. 确认 commit ID 正确
2. 检查 `GITLAB_PROJECT_ID` 是否正确
3. 验证 commit 是否在该项目中

### 问题：Python 依赖缺失

**解决方案：**
```bash
pip install python-dotenv requests
```

## 贡献

欢迎提交 Issue 和 Pull Request 来改进这个 skill！

### 添加新的审查规则

1. 在 [UNITY_GUIDELINES.md](unity-code-review/UNITY_GUIDELINES.md) 中添加规则说明
2. 在 [PERFORMANCE_CHECKLIST.md](unity-code-review/PERFORMANCE_CHECKLIST.md) 中添加检查项
3. 在 [SKILL.md](unity-code-review/SKILL.md) 的检查清单中添加对应项

### 改进脚本

脚本位于 `scripts/` 目录，使用标准的 Python 3.8+。

## 许可证

MIT License

## 致谢

基于 Claude Code 的 Skill 系统开发，参考了 Unity 官方最佳实践和社区经验。

## 相关资源

- [Claude Code 文档](https://code.claude.com/docs)
- [Unity 最佳实践](https://docs.unity3d.com/Manual/BestPracticeGuides.html)
- [GitLab API 文档](https://docs.gitlab.com/ee/api/)

## 更新日志

### v1.0.0 (2026-01-11)
- 初始版本
- 支持 commit ID 和自然语言搜索
- 完整的 Unity 2022.3+ 审查规则
- GitLab API 集成
- 结构化报告生成
