---
name: unity-code-review
description: Review Unity code with comprehensive analysis. Supports GitLab commits (by ID or search query) and local Unity projects (full project or specific paths). Analyzes C# scripts for Unity 2022.3+ with performance, architecture, and best practice checks.
allowed-tools: Bash, Read, Write, Grep, Glob
user-invocable: true
---

# Unity Code Review

**你现在是 Unity Code Review 技能。**

**重要: 用户调用此技能时可能带有参数(如 commit ID 或 "local")。**
**请立即向下滚动查看"核心执行逻辑"部分,了解如何处理这些参数。**

自动分析 Unity 项目代码,支持 GitLab commit 审查和本地工程深度分析,执行全面的代码审查,生成结构化的审查报告。

## 核心执行逻辑(必须首先执行)

**CRITICAL: 当技能被调用时,你会在对话上下文中看到用户传入的参数。**

你需要**立即检查用户消息或 `<command-args>` 标签**中的内容,然后根据参数类型执行对应操作。

### 参数识别规则(按优先级执行)

#### 1. 如果参数看起来像 Commit ID
- **特征**: 7-40位字符,仅包含十六进制(0-9a-f)
- **示例**: `9e1a2ff4d`, `1dcf2dec293`, `abc123def456`
- **动作**: **立即执行** `python scripts/get_commit.py <commit-id>`
- **禁止**: 不要询问用户,直接进入代码分析流程

#### 2. 如果参数包含 "local" 关键字
- **特征**: 包含 `local` 或 `--local` 或 `local:路径`
- **示例**: `local`, `--local`, `local:Assets/Scripts`
- **动作**: **立即执行** `python scripts/analyze_local.py` 相应命令
- **禁止**: 不要询问用户,直接进入分析流程

#### 3. 如果参数是多个 Commit IDs
- **特征**: 多个commit ID,用逗号或空格分隔
- **示例**: `abc123,def456`, `abc123 def456 ghi789`
- **动作**: **立即执行** `python scripts/get_commit.py` 传入所有IDs

#### 4. 如果参数包含自动化标志
- **特征**: 包含 `--auto`, `--first`, `--all`, `--last-week` 等
- **示例**: `最近的提交 --auto`, `--last-week --all`
- **动作**: **立即执行** `python scripts/search_commits.py` 相应命令

#### 5. 如果没有任何参数
- **特征**: 参数为空或不存在
- **动作**: 此时才允许输出功能菜单,询问用户需求

### 关键提示

**当你看到技能被调用时,请按照以下步骤操作:**

1. **查找参数**: 检查用户的消息内容,参数通常紧跟在 `/unity-code-review` 之后
2. **快速判断**: 参数是 commit ID? local? 还是其他?
3. **立即执行**: 不要问用户"你想做什么",直接运行对应的 Python 脚本
4. **只有在没有参数时**: 才显示菜单让用户选择

**示例对话:**
```
用户: /unity-code-review 9e1a2ff4d
你的正确响应: 正在获取 commit 信息... [立即运行 python scripts/get_commit.py 9e1a2ff4d]

用户: /unity-code-review local
你的正确响应: 正在分析本地项目... [立即运行 python scripts/analyze_local.py ...]

用户: /unity-code-review
你的正确响应: 我将帮你审查 Unity 代码。请选择... [显示菜单]
```

## 使用方法

### 模式匹配

- **模式**: `/unity-code-review <commit-id>,[<commit-id2>,<commit-id3>...]`
- **模式**: `/unity-code-review 自然语言参数`

### GitLab Commit 审查

#### 方式 1: 指定 Commit ID
```
/unity-code-review <commit-id>
```

#### 方式 2: 批量审查多个 Commits（自动化）
```
# 逗号分隔多个 commit IDs
/unity-code-review abc123,def456,ghi789

# 空格分隔（需要用引号）
/unity-code-review "abc123 def456 ghi789"
```

#### 方式 3: 自然语言查询 + 自动化参数
```
# 自动选择第一个结果（无需人工交互）
/unity-code-review 最近的提交 --auto

# 自动选择前 3 个结果
/unity-code-review 昨天的更改 --first 3

# 自动选择所有搜索结果
/unity-code-review 关于UI的改动 --all

# 上周所有提交（自动）
/unity-code-review --last-week --all

# 指定日期范围（自动）
/unity-code-review --since 2026-01-01 --all
```

### 本地工程分析

#### 方式 3: 分析整个项目
```
/unity-code-review local
/unity-code-review --local
```
分析当前目录下的整个 Unity 项目

#### 方式 4: 分析指定路径
```
/unity-code-review local:Assets/Scripts/Player
/unity-code-review --path Assets/Scripts/Combat
```
分析指定目录或文件

#### 方式 5: 分析特定文件
```
/unity-code-review local:Assets/Scripts/PlayerController.cs
```

#### 方式 6: 深度分析选项
```
/unity-code-review local --depth full
/unity-code-review local --depth quick
```
- `quick`: 快速扫描（仅检查严重问题，适合大型项目）
- `full`: 完整分析（默认，包括所有检查项）

## 工作流程

当收到审查请求时，首先判断审查类型：

### 流程 A: GitLab Commit 审查

#### Step 1: 解析参数并获取 Commit 信息

**情况 1: 单个 commit ID**
```bash
python scripts/get_commit.py <commit-id>
```

**情况 2: 批量 commit IDs（自动化）**
```bash
# 支持逗号或空格分隔
python scripts/get_commit.py abc123,def456,ghi789
# 或
python scripts/get_commit.py abc123 def456 ghi789
```

**情况 3: 自然语言查询（手动交互）**
```bash
python scripts/search_commits.py "<search-query>"
# 返回多个结果，需要用户选择
```

**情况 4: 自然语言查询 + 自动化参数（完全自动）**
```bash
# 自动选择第一个
python scripts/search_commits.py "最近的提交" --auto

# 自动选择前 N 个
python scripts/search_commits.py "UI改动" --first 3

# 自动选择所有
python scripts/search_commits.py "bug修复" --all

# 上周所有提交
python scripts/search_commits.py --last-week --all
```

**情况 5: 批量审查（高级）**
```bash
# 使用 batch_review.py 进行批量审查
python scripts/batch_review.py --search "最近的提交" --all
python scripts/batch_review.py --commits abc123,def456,ghi789
python scripts/batch_review.py --last-week --all
```

### 流程 B: 本地工程分析

#### Step 1: 扫描本地代码

分析整个项目：
```bash
python scripts/analyze_local.py --path . --depth full
```

分析指定路径：
```bash
python scripts/analyze_local.py --path Assets/Scripts/Player --depth full
```

快速扫描（仅严重问题）：
```bash
python scripts/analyze_local.py --path . --depth quick
```

分析单个文件：
```bash
python scripts/analyze_local.py --file Assets/Scripts/PlayerController.cs
```

#### Step 1.5: 项目结构分析

本地工程分析会额外包含：

**架构分析：**
- [ ] 项目结构是否合理（Scripts/Prefabs/Scenes 组织）
- [ ] 依赖关系图（哪些脚本依赖哪些）
- [ ] 循环依赖检测
- [ ] 模块化程度评估
- [ ] 命名空间使用情况

**统计信息：**
- C# 脚本总数
- 代码行数统计
- 平均文件大小
- 最大/最复杂的文件
- MonoBehaviour vs 普通类的比例
- ScriptableObject 使用情况

**热点问题汇总：**
- 在多个文件中重复出现的问题
- 项目级别的性能瓶颈
- 缺失的最佳实践（如缺少对象池）

### 流程 C: 通用分析步骤

#### Step 2: 分析代码变更（适用于所有类型）

对于获取到的 commit，执行以下分析：

#### 2.1 基础信息
- Commit ID
- 作者和时间
- Commit 消息
- 修改文件列表
- 代码变更统计（增加/删除行数）

#### 2.2 Unity 专项检查

**性能问题：**
- [ ] 检查 Update/FixedUpdate/LateUpdate 中的高开销操作
- [ ] 检查是否有不必要的 GetComponent 调用
- [ ] 检查是否有 Find/FindObjectOfType 在循环中使用
- [ ] 检查字符串拼接是否使用 StringBuilder
- [ ] 检查是否有频繁的内存分配（new, LINQ 等）
- [ ] 检查协程使用是否合理

**内存管理：**
- [ ] 检查对象池使用情况
- [ ] 检查资源加载和卸载是否配对
- [ ] 检查是否有内存泄漏风险（事件未取消订阅等）
- [ ] 检查大型数组/集合的使用

**Unity 最佳实践：**
- [ ] MonoBehaviour 生命周期方法使用是否正确
- [ ] SerializeField 使用是否合理
- [ ] 是否正确使用 Unity 的序列化系统
- [ ] ScriptableObject 使用是否恰当
- [ ] Prefab 引用是否正确处理

**代码质量：**
- [ ] 命名规范（遵循 Unity C# 风格指南）
- [ ] 代码复用性
- [ ] 单一职责原则
- [ ] 注释质量（特别是公共 API）
- [ ] 错误处理

**安全性：**
- [ ] 输入验证
- [ ] 边界检查
- [ ] 空引用检查
- [ ] 除零检查

**Unity 2022.3+ 特性：**
- [ ] 是否使用了新的 Input System
- [ ] 是否正确使用 URP/HDRP
- [ ] 是否利用了 Job System 或 Burst
- [ ] Netcode for GameObjects 使用（如适用）

#### 2.3 代码审查建议

基于以上检查，生成：
1. **严重问题** (Critical)：必须修复的问题
2. **警告** (Warning)：建议修复的问题
3. **建议** (Suggestion)：优化建议
4. **优秀实践** (Good Practice)：值得表扬的代码

### Step 3: 生成审查报告

#### GitLab Commit 审查报告格式：

生成的报告应包含以下结构：

```markdown
# Unity Code Review Report

## Commit 信息
- **Commit ID**: `abc123...`
- **作者**: 张三
- **时间**: 2026-01-11 14:30:00
- **消息**: 实现角色移动系统

## 变更摘要
- 修改文件数: 5
- 新增行数: +120
- 删除行数: -45
- 主要变更:
  - Assets/Scripts/Player/PlayerController.cs
  - Assets/Scripts/Input/InputManager.cs

## 审查结果

### ⛔ 严重问题 (Critical)
1. **PlayerController.cs:45** - 在 Update 中使用 Find
   ```csharp
   // 问题代码
   void Update() {
       GameObject player = GameObject.Find("Player");
   }
   ```
   **建议**: 在 Awake/Start 中缓存引用

### ⚠️ 警告 (Warning)
1. **InputManager.cs:23** - 频繁的字符串拼接
   ```csharp
   string log = "Input: " + inputType + " at " + Time.time;
   ```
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
- **需要优化的地方**: 2 处

## 建议优先级
1. 修复 PlayerController 中的 Find 调用 (Critical)
2. 优化字符串拼接 (Warning)
3. 考虑添加对象池 (Suggestion)

## 详细审查

[包含每个文件的详细分析]

## 总结
本次提交实现了角色移动系统，整体代码质量良好，但存在一处严重的性能问题需要立即修复。建议在合并前解决所有 Critical 级别的问题。
```

### Step 4: 保存审查报告

生成审查报告后，**必须**将报告保存为 markdown 文件：

#### 4.1 确定文件名

根据输入类型生成合适的文件名：

**情况 1: Commit ID 输入**
```
格式: review_<commit-short-id>_<date>.md
示例: review_abc123d_20260114.md
```
- 使用 commit ID 的前 7 位
- 添加当前日期（YYYYMMDD 格式）

**情况 2: 自然语言查询输入**
```
格式: review_<sanitized-query>_<date>.md
示例: review_latest-commit_20260114.md
```
- 将自然语言转换为文件名安全的格式：
  - 中文转拼音或使用英文描述（如"最近的提交" → "latest-commit"）
  - 空格替换为连字符 `-`
  - 移除特殊字符，只保留字母、数字、连字符
  - 限制长度在 50 字符以内

**情况 3: 批量审查**
```
格式: review_batch_<count>commits_<date>.md
示例: review_batch_3commits_20260114.md
```

**情况 4: 本地工程分析**
```
格式: review_local_<path-name>_<date>.md
示例: review_local_full-project_20260114.md
示例: review_local_combat-module_20260114.md
```

#### 4.2 创建保存目录

使用 Bash 工具确保 `reviews/` 目录存在：

```bash
mkdir -p reviews
```

#### 4.3 保存报告文件

使用 Write 工具将生成的完整报告保存到文件：

```bash
# 保存路径示例
reviews/review_abc123d_20260114.md
```

#### 4.4 确认保存成功

保存后向用户显示：
```
✅ 审查报告已保存: reviews/review_abc123d_20260114.md
```

#### 文件名生成示例

```python
# 伪代码示例（供参考）
import re
from datetime import datetime

def generate_filename(input_type, input_value):
    date_str = datetime.now().strftime("%Y%m%d")

    if input_type == "commit_id":
        # 使用 commit ID 前7位
        short_id = input_value[:7]
        return f"review_{short_id}_{date_str}.md"

    elif input_type == "natural_language":
        # 清理自然语言输入
        sanitized = input_value.lower()
        sanitized = re.sub(r'[^\w\s-]', '', sanitized)  # 移除特殊字符
        sanitized = re.sub(r'\s+', '-', sanitized)       # 空格转连字符
        sanitized = sanitized[:50]                       # 限制长度
        return f"review_{sanitized}_{date_str}.md"

    elif input_type == "batch":
        count = len(input_value)
        return f"review_batch_{count}commits_{date_str}.md"

    elif input_type == "local":
        path_name = input_value.replace('/', '-').replace('\\', '-')
        path_name = path_name[:50]
        return f"review_local_{path_name}_{date_str}.md"
```

#### 重要提示

1. **始终保存报告** - 每次生成报告后都必须保存，不要跳过此步骤
2. **路径使用** - 保存到 `reviews/` 子目录，保持工作目录整洁
3. **文件名唯一性** - 使用日期确保不会覆盖同一天的其他报告（如果需要，可添加时间戳）
4. **字符安全** - 确保文件名不包含操作系统不支持的特殊字符
5. **用户反馈** - 保存后明确告知用户文件路径，方便查看

#### 本地工程分析报告格式：

```markdown
# Unity Project Analysis Report

## 项目概览
- **分析时间**: 2026-01-11 15:30:00
- **项目路径**: /Users/dev/MyUnityProject
- **Unity 版本**: 2022.3.15f1
- **分析范围**: 完整项目
- **分析深度**: Full

## 统计摘要
- **总脚本数**: 156 个
- **代码总行数**: 12,450 行
- **平均文件行数**: 79 行
- **最大文件**: GameManager.cs (456 行)
- **MonoBehaviour**: 89 个 (57%)
- **ScriptableObject**: 12 个 (8%)
- **普通类**: 55 个 (35%)

## 问题统计
- ⛔ **严重问题**: 5 个
- ⚠️ **警告**: 23 个
- 💡 **建议**: 47 个
- ✅ **优秀实践**: 15 个

## 架构分析

### 项目结构
```
Assets/
├── Scripts/
│   ├── Player/ (23 files) ✅
│   ├── Enemy/ (18 files) ✅
│   ├── Combat/ (12 files) ⚠️ 发现循环依赖
│   ├── UI/ (31 files) ✅
│   ├── Managers/ (8 files) ⚠️ 职责过重
│   └── Utils/ (15 files) ✅
```

### 依赖分析
- **命名空间使用率**: 60% (建议提高到 80%+)
- **循环依赖**: 2 处 ⛔
  1. Player → Enemy → Spawner → Player
  2. GameManager → UIManager → EventSystem → GameManager
- **最大依赖深度**: 7 层 (正常范围)
- **模块化评分**: 7.5/10

### 设计模式使用
- ✅ Singleton: 8 处（适度使用）
- ✅ Object Pool: 3 处
- ⚠️ Observer: 未充分利用（建议使用 Unity Events）
- ❌ Factory: 缺失（建议在敌人生成中使用）

## 热点问题

### 性能瓶颈（Top 5）
1. **PlayerController.cs:89** - Update 中调用 GameObject.Find ⛔
2. **EnemyAI.cs:145** - FixedUpdate 中使用 FindObjectOfType ⛔
3. **UIManager.cs:234** - 频繁的字符串拼接 (每帧) ⚠️
4. **InventorySystem.cs:178** - LINQ 查询在 Update 中 ⚠️
5. **BulletSpawner.cs:56** - 频繁 Instantiate，缺少对象池 💡

### 内存问题（Top 3）
1. **ResourceManager.cs:123** - 资源加载后未卸载 ⛔
2. **EventManager.cs:67** - 事件未取消订阅，潜在内存泄漏 ⛔
3. **TextureCache.cs:89** - 缓存无限增长 ⚠️

### 代码质量问题
- **重复代码**: 检测到 15 处相似代码块
- **过长方法**: 8 个方法超过 100 行
- **过深嵌套**: 12 处嵌套深度 > 4
- **魔法数字**: 67 处硬编码数值

## 详细问题列表

### ⛔ 严重问题 (Critical)

#### 1. PlayerController.cs:89 - Update 中频繁调用 Find
```csharp
void Update() {
    GameObject enemy = GameObject.Find("Enemy"); // ⛔ 每帧调用，严重性能问题
    if (enemy != null) {
        // ...
    }
}
```
**影响**: 严重性能问题，每帧遍历场景
**建议**: 在 Start 中缓存引用或使用事件系统
**优先级**: 🔴 最高

#### 2. ResourceManager.cs:123 - 资源未卸载
```csharp
public Sprite LoadSprite(string path) {
    return Resources.Load<Sprite>(path); // ⛔ 加载后未跟踪，无法卸载
}
```
**影响**: 内存持续增长，可能导致崩溃
**建议**: 实现资源引用计数或使用 Addressables
**优先级**: 🔴 最高

[... 更多严重问题 ...]

### ⚠️ 警告 (Warning)

#### 1. UIManager.cs:234 - 频繁字符串拼接
```csharp
void Update() {
    scoreText.text = "Score: " + score + " / " + maxScore; // ⚠️ 每帧创建新字符串
}
```
**影响**: 产生垃圾回收压力
**建议**: 仅在分数变化时更新，使用 StringBuilder
**优先级**: 🟡 中等

[... 更多警告 ...]

### 💡 建议 (Suggestion)

#### 1. BulletSpawner.cs - 缺少对象池
**当前实现**: 每次射击都 Instantiate 新子弹
**建议**: 实现对象池以提升性能
**预期收益**: 减少 GC 峰值，提升射击流畅度

[... 更多建议 ...]

## 模块详细报告

### Player 模块 (23 files)
- **代码行数**: 2,145 行
- **平均复杂度**: 中等
- **问题数**: 严重 1 / 警告 3 / 建议 8
- **评分**: 8/10
- **主要问题**: PlayerController 中的 Find 调用

### Enemy 模块 (18 files)
- **代码行数**: 1,876 行
- **平均复杂度**: 较高
- **问题数**: 严重 2 / 警告 5 / 建议 12
- **评分**: 6.5/10
- **主要问题**: AI 逻辑性能问题，缺少状态机

[... 更多模块分析 ...]

## 优秀实践

1. ✅ **PlayerInput.cs** - 正确使用新 Input System
2. ✅ **HealthSystem.cs** - 良好的事件驱动架构
3. ✅ **ConfigData.cs** - 合理使用 ScriptableObject 配置
4. ✅ **ObjectPool.cs** - 通用对象池实现优秀

## 改进建议

### 立即修复（本周内）
1. 移除所有 Update 中的 Find/FindObjectOfType 调用
2. 修复资源加载未释放的内存泄漏
3. 解决事件未取消订阅的问题

### 短期改进（本月内）
1. 为子弹、特效等频繁创建的对象添加对象池
2. 优化 UI 更新逻辑，避免每帧刷新
3. 重构循环依赖，改善架构

### 长期优化（下个迭代）
1. 提高命名空间使用率到 80%+
2. 引入状态机模式管理敌人 AI
3. 考虑使用 Addressables 替代 Resources
4. 添加单元测试覆盖核心逻辑

## 总结

本项目整体代码质量**良好**（7.5/10），但存在 **5 个严重性能和内存问题**需要立即修复。

**优点:**
- 项目结构清晰，模块划分合理
- 较好地使用了 Unity 2022.3+ 的新特性
- 部分模块展现了良好的设计模式应用

**待改进:**
- 存在严重的性能瓶颈（Update 中的 Find 调用）
- 内存管理需要加强（资源未释放）
- 需要解决循环依赖以提高可维护性

**建议**: 优先修复所有 Critical 级别问题后再添加新功能。预计修复时间：2-3 天。
```

## Unity 代码审查规则

详细的 Unity 代码审查规则和最佳实践，请参考：
- [UNITY_GUIDELINES.md](UNITY_GUIDELINES.md) - Unity 开发规范
- [PERFORMANCE_CHECKLIST.md](PERFORMANCE_CHECKLIST.md) - 性能检查清单

## 配置

在项目根目录或 `~/.claude/` 下创建 `.env` 文件：

```env
GITLAB_URL=https://gitlab.your-company.com
GITLAB_TOKEN=your_personal_access_token
GITLAB_PROJECT_ID=123
```

## 脚本说明

### get_commit.py
获取指定 commit 的详细信息和代码变更

**使用:**
```bash
python scripts/get_commit.py abc123def456
```

**输出:**
```json
{
  "id": "abc123def456",
  "author": "张三",
  "message": "实现角色移动系统",
  "files": [...],
  "diff": "..."
}
```

### search_commits.py
根据自然语言搜索 commits

**使用:**
```bash
# 基本搜索
python scripts/search_commits.py "最近的提交"

# 自动选择第一个
python scripts/search_commits.py "最近的提交" --auto

# 自动选择前 3 个
python scripts/search_commits.py "UI改动" --first 3

# 自动选择所有
python scripts/search_commits.py "bug修复" --all

# 只输出 commit IDs（用于管道）
python scripts/search_commits.py "最近的提交" --all --output-ids

# 时间范围
python scripts/search_commits.py --last-week --all
python scripts/search_commits.py --since "2026-01-01" --all
```

**参数:**
- `--auto`: 自动选择第一个结果（无需人工交互）
- `--first N`: 自动选择前 N 个结果
- `--all`: 自动选择所有结果
- `--output-ids`: 只输出 commit IDs（每行一个，用于管道）
- `--since DATE`: 指定起始日期（YYYY-MM-DD）
- `--last-week`: 上周的提交
- `--last-month`: 上月的提交
- `--limit N`: 最大返回数量（默认20）
- `--quiet`: 安静模式

### batch_review.py
批量审查多个 commits

**使用:**
```bash
# 批量审查多个 commits
python scripts/batch_review.py --commits abc123,def456,ghi789

# 从文件读取
python scripts/batch_review.py --from-file commits.txt

# 从管道读取
git log --format=%H --since="1 week ago" | python scripts/batch_review.py --from-stdin

# 搜索并批量审查
python scripts/batch_review.py --search "UI改动" --all
python scripts/batch_review.py --last-week --all
python scripts/batch_review.py --since "2026-01-01" --first 5

# 输出 JSON 格式
python scripts/batch_review.py --commits abc123,def456 --json
```

**参数:**
- `--commits`: 多个 commit IDs（逗号或空格分隔）
- `--from-file`: 从文件读取 commit 列表
- `--from-stdin`: 从标准输入读取
- `--search`: 搜索查询
- `--auto/--first/--all`: 自动选择参数
- `--last-week/--last-month`: 时间快捷方式
- `--since DATE`: 起始日期
- `--output FILE`: 输出文件名
- `--json`: 输出 JSON 格式
- `--quiet`: 安静模式

**输出:**
生成批量审查报告，包含：
- 审查摘要（总数、成功、失败）
- 代码变更统计
- 所有 commits 列表
- 下一步操作建议

### analyze_local.py
分析本地 Unity 项目代码

**使用:**
```bash
# 分析整个项目
python scripts/analyze_local.py --path . --depth full

# 分析指定目录
python scripts/analyze_local.py --path Assets/Scripts/Player

# 快速扫描（仅严重问题）
python scripts/analyze_local.py --path . --depth quick

# 分析单个文件
python scripts/analyze_local.py --file Assets/Scripts/PlayerController.cs

# 生成依赖关系图
python scripts/analyze_local.py --path . --generate-graph

# 仅统计信息
python scripts/analyze_local.py --path . --stats-only
```

**参数说明:**
- `--path`: 要分析的目录路径
- `--file`: 要分析的单个文件路径
- `--depth`: 分析深度 (`quick` 或 `full`，默认 `full`)
- `--generate-graph`: 生成依赖关系图（保存为 SVG）
- `--stats-only`: 仅输出统计信息，不进行详细分析
- `--exclude`: 排除的路径模式（如 `--exclude "*/Tests/*,*/Editor/*"`）
- `--format`: 输出格式 (`markdown`, `json`, `html`，默认 `markdown`)

**输出:**
```json
{
  "summary": {
    "total_scripts": 156,
    "total_lines": 12450,
    "mono_behaviours": 89,
    "scriptable_objects": 12,
    "critical_issues": 5,
    "warnings": 23,
    "suggestions": 47
  },
  "architecture": {
    "namespace_usage": "60%",
    "circular_dependencies": ["Player -> Enemy -> Spawner -> Player"],
    "modularity_score": 7.5
  },
  "files": [...],
  "issues": [...]
}
```

## 示例

### 示例 1: 审查特定 commit (GitLab)
```
User: /unity-code-review a1b2c3d4

Claude: 正在获取 commit 信息...
[运行 get_commit.py]

已找到 commit:
- ID: a1b2c3d4
- 作者: 张三
- 消息: 添加玩家跳跃功能

正在分析代码变更...

[生成完整的审查报告]

正在保存报告...
[创建 reviews 目录并保存]

✅ 审查报告已保存: reviews/review_a1b2c3d_20260114.md
```

### 示例 2: 自然语言搜索 + 自动化（GitLab）
```
User: /unity-code-review 昨天关于 UI 的改动 --auto

Claude: 正在搜索相关 commits...
[运行 search_commits.py --auto]

找到 3 个相关 commits，自动选择第一个:
- b2c3d4e5 - 修复 UI 按钮点击问题

正在分析代码变更...

[生成完整的审查报告]

正在保存报告...

✅ 审查报告已保存: reviews/review_b2c3d4e_20260114.md
```

### 示例 2.1: 批量审查多个 Commits（自动化）
```
User: /unity-code-review abc123,def456,ghi789

Claude: 正在批量处理 3 个 commits...
[运行 get_commit.py abc123,def456,ghi789]

[1/3] 处理 abc123...
[2/3] 处理 def456...
[3/3] 处理 ghi789...

批量审查完成，正在生成综合报告...

[生成包含 3 个 commits 的批量审查报告]

正在保存报告...

✅ 审查报告已保存: reviews/review_batch_3commits_20260114.md
```

### 示例 2.2: 自动审查所有搜索结果
```
User: /unity-code-review --last-week --all

Claude: 正在搜索上周的所有提交...
[运行 search_commits.py --last-week --all]

找到 12 个 commits，自动选择全部

正在批量处理...
[运行 batch_review.py]

批量审查完成，正在生成综合报告...

[显示批量审查摘要]

正在保存报告...

✅ 审查报告已保存: reviews/review_batch_12commits_20260114.md
```

### 示例 3: 分析整个本地项目
```
User: /unity-code-review local

Claude: 正在分析本地 Unity 项目...
[运行 analyze_local.py --path . --depth full]

项目扫描完成：
- 总脚本数: 156 个
- 代码总行数: 12,450 行
- MonoBehaviour: 89 个
- ScriptableObject: 12 个

正在进行深度分析...

发现的问题：
⛔ 严重问题: 5 个
⚠️ 警告: 23 个
💡 建议: 47 个

架构分析：
- 命名空间使用率: 60% (建议提高)
- 发现循环依赖: 1 处
  Player -> Enemy -> Spawner -> Player
- 模块化评分: 7.5/10

[生成完整的项目审查报告]

正在保存报告...

✅ 审查报告已保存: reviews/review_local_full-project_20260114.md
```

### 示例 4: 分析指定目录
```
User: /unity-code-review local:Assets/Scripts/Combat

Claude: 正在分析 Combat 模块...
[运行 analyze_local.py --path Assets/Scripts/Combat --depth full]

Combat 模块分析：
- 文件数: 12 个
- 代码行数: 1,850 行
- 平均复杂度: 中等

发现的主要问题：
⛔ CombatManager.cs:145 - Update 中使用 FindObjectOfType
⚠️ DamageCalculator.cs:67 - 频繁的装箱/拆箱操作
💡 WeaponController.cs - 建议使用对象池管理子弹

[生成详细的模块审查报告]

正在保存报告...

✅ 审查报告已保存: reviews/review_local_Assets-Scripts-Combat_20260114.md
```

### 示例 5: 快速扫描大型项目
```
User: /unity-code-review local --depth quick

Claude: 正在快速扫描项目（仅检查严重问题）...
[运行 analyze_local.py --path . --depth quick]

快速扫描完成（耗时 15 秒）：
- 扫描文件: 423 个
- 发现严重问题: 12 个

严重问题列表：
1. PlayerController.cs:89 - Update 中调用 Find
2. EnemySpawner.cs:134 - 无限循环风险
3. InventorySystem.cs:256 - 潜在的空引用
...

建议：运行完整分析以获取更详细的报告

正在保存报告...

✅ 审查报告已保存: reviews/review_local_quick-scan_20260114.md
```

### 示例 6: 生成依赖关系图
```
User: /unity-code-review local --generate-graph

Claude: 正在生成项目依赖关系图...
[运行 analyze_local.py --path . --generate-graph]

依赖分析完成：
- 总依赖关系: 234 条
- 循环依赖: 2 处
- 最大依赖深度: 7 层

已生成依赖图: dependency_graph.svg

循环依赖详情：
1. Player -> Inventory -> Item -> Player
2. GameManager -> UIManager -> EventSystem -> GameManager

建议重构这些循环依赖以提高代码可维护性。

[同时生成文本报告]

正在保存报告...

✅ 审查报告已保存: reviews/review_local_dependency-graph_20260114.md
✅ 依赖关系图已保存: reviews/dependency_graph_20260114.svg
```

## 注意事项

### GitLab Commit 审查
- 确保 GitLab 访问权限已正确配置
- **所有审查报告都必须保存在 `reviews/` 文件夹下**
- 报告文件名格式：`review_<identifier>_<date>.md`
- 大型 commit（>100 个文件变更）会进行分批分析

### 本地工程分析
- 确保在 Unity 项目根目录（包含 Assets 文件夹）或其子目录运行
- 首次运行大型项目时建议使用 `--depth quick` 快速了解问题
- **所有分析报告都必须保存在 `reviews/` 文件夹下**
- 报告文件名格式：`review_local_<path-description>_<date>.md`
- 依赖关系图生成需要额外的 graphviz 库：`pip install graphviz`
- 可以使用 `--exclude` 排除 Tests、Editor 等不需要分析的目录
- HTML 格式报告支持交互式查看和问题导航

### 通用注意事项
- 二进制文件（.prefab, .unity, .meta）会跳过详细分析
- 对于 .cs 文件，会进行完整的代码质量检查
- 分析过程中会创建临时缓存以加速后续分析
- 支持多线程分析以提高大型项目的扫描速度
- **重要：每次生成审查报告后都必须保存为 markdown 文件**
- **保存报告时使用 Write 工具，不要使用 Bash 命令**
- **保存成功后，向用户明确显示保存的文件路径**
