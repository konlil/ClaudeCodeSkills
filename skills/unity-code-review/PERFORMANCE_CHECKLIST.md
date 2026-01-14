# Unity 性能检查清单

快速参考清单，用于代码审查时的性能检查。

## 高优先级检查（Critical）

### Update/FixedUpdate/LateUpdate 循环
- [ ] 没有 `GameObject.Find()` 或 `GameObject.FindObjectOfType()`
- [ ] 没有频繁的 `GetComponent()` 调用（应该缓存）
- [ ] 没有 `Camera.main`（应该缓存）
- [ ] 没有字符串拼接（使用 StringBuilder 或插值）
- [ ] 没有 `new` 关键字创建临时对象
- [ ] 距离比较使用 `sqrMagnitude` 而不是 `Distance()`
- [ ] 没有在循环中使用 LINQ

### 内存管理
- [ ] 频繁创建/销毁的对象使用对象池
- [ ] 事件订阅在 OnEnable/OnDisable 中正确配对
- [ ] 协程中的 WaitForSeconds 被缓存
- [ ] 资源加载和卸载配对（Resources.Load/UnloadAsset）
- [ ] 没有静态事件导致的内存泄漏

### 引用缓存
- [ ] Transform 组件缓存
- [ ] Rigidbody/Collider 组件缓存
- [ ] Animator 组件缓存
- [ ] Camera 引用缓存
- [ ] 其他常用组件缓存

## 中优先级检查（Warning）

### 代码质量
- [ ] 避免使用 SendMessage（类型不安全、性能差）
- [ ] 字符串比较使用 `string.IsNullOrEmpty()`
- [ ] 避免在 Start/Awake 中进行重度计算
- [ ] 物理操作在 FixedUpdate 中执行
- [ ] 避免大量使用 `foreach`（考虑 for 循环）

### Unity 最佳实践
- [ ] MonoBehaviour 生命周期方法使用正确
- [ ] SerializeField 使用合理（私有字段 + Inspector 可见）
- [ ] 避免公共字段（使用属性）
- [ ] Prefab 实例化后设置父对象
- [ ] 使用 CompareTag 而不是 tag == "string"

### 内存优化
- [ ] 列表使用 Clear() 而不是创建新列表
- [ ] 数组大小预分配（避免动态扩容）
- [ ] 避免装箱/拆箱操作
- [ ] 字典/哈希集合使用容量初始化

## 低优先级检查（Suggestion）

### 代码组织
- [ ] 类职责单一
- [ ] 方法长度合理（< 50 行）
- [ ] 避免深层嵌套（< 4 层）
- [ ] 魔法数字使用常量或配置

### 命名规范
- [ ] 类名 PascalCase
- [ ] 方法名 PascalCase
- [ ] 私有字段 camelCase
- [ ] 常量 PascalCase 或 UPPER_CASE
- [ ] 有意义的变量名（避免 a, b, tmp）

### 注释和文档
- [ ] 公共 API 有 XML 文档注释
- [ ] 复杂逻辑有解释注释
- [ ] TODO/FIXME 标记待办事项

### 错误处理
- [ ] 空引用检查
- [ ] 数组边界检查
- [ ] 除零检查
- [ ] 参数验证

## Unity 2022.3+ 特性检查

### 新特性使用
- [ ] 考虑使用新 Input System
- [ ] URP/HDRP 正确配置
- [ ] 考虑使用 Job System（大量数据处理）
- [ ] 考虑使用 Burst Compiler（数学密集计算）
- [ ] 考虑使用 ECS（大规模实体管理）

### 渲染优化
- [ ] Mesh Batching 友好（共享材质）
- [ ] GPU Instancing 使用（相同 Mesh+Material）
- [ ] Texture Atlasing（减少 Draw Calls）
- [ ] LOD（Level of Detail）使用

## 特定场景检查

### UI 代码
- [ ] 避免每帧更新 UI（使用事件驱动）
- [ ] Canvas 分层（静态/动态分离）
- [ ] Text Mesh Pro 而不是 Legacy Text
- [ ] Image 使用 Sprite Atlas
- [ ] 避免 Layout Group 嵌套过深

### 物理代码
- [ ] 物理操作在 FixedUpdate
- [ ] 使用 Raycast 而不是 OnTrigger（适当场景）
- [ ] Layer Mask 正确使用（限制碰撞检测）
- [ ] 物理材质正确配置
- [ ] 避免过小的碰撞体（性能问题）

### AI 代码
- [ ] NavMesh 烘焙优化
- [ ] 寻路频率控制（不是每帧）
- [ ] 视野检测使用球形/扇形范围
- [ ] 状态机使用（避免大量 if/else）

### 移动平台
- [ ] 避免使用反射
- [ ] 减少 Draw Calls（< 100）
- [ ] 纹理压缩格式正确（ASTC/ETC2）
- [ ] 音频压缩（Vorbis/MP3）
- [ ] 避免大量透明物体重叠

## 安全性检查

- [ ] 输入验证（特别是网络数据）
- [ ] 避免硬编码敏感信息
- [ ] 玩家数据加密存储
- [ ] 防作弊措施（服务器验证）

## 常见问题快速参考

| 问题 | 严重性 | 解决方案 |
|------|--------|----------|
| Update 中使用 Find | Critical | 在 Start 中缓存 |
| Update 中 GetComponent | Critical | 在 Awake 中缓存 |
| 字符串拼接 | Warning | 使用 StringBuilder 或插值 |
| new 关键字在循环中 | Warning | 使用对象池 |
| 事件未取消订阅 | Critical | 在 OnDisable 中取消 |
| 使用 SendMessage | Warning | 改用直接引用或事件 |
| Distance() 在循环中 | Warning | 使用 sqrMagnitude |
| foreach 在性能关键代码 | Suggestion | 改用 for 循环 |
| LINQ 在 Update 中 | Warning | 改用传统循环 |
| Camera.main 在循环中 | Warning | 缓存引用 |

## 审查流程建议

1. **第一遍**：扫描 Critical 级别问题
2. **第二遍**：检查 Warning 级别问题
3. **第三遍**：评估 Suggestion 级别优化
4. **最后**：整体架构和设计评审

## 评分标准

- **9-10 分**: 无 Critical，少于 2 个 Warning
- **7-8 分**: 无 Critical，少于 5 个 Warning
- **5-6 分**: 1-2 个 Critical 或多个 Warning
- **3-4 分**: 多个 Critical 问题
- **1-2 分**: 严重的性能或架构问题

## 自动化检查建议

以下问题可以通过工具自动检测：
- 命名规范（Roslyn 分析器）
- 空引用检查（静态分析）
- 性能热点（Unity Profiler）
- 内存泄漏（Memory Profiler）
- Draw Calls（Frame Debugger）
