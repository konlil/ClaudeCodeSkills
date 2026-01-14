# Unity 代码审查规则和最佳实践

本文档详细说明了 Unity 2022.3+ 项目的代码审查标准和最佳实践。

## 1. 性能优化规则

### 1.1 Update 循环优化

**Critical 级别问题:**

❌ **避免在 Update 中使用 Find/FindObjectOfType**
```csharp
// 错误示例
void Update() {
    GameObject player = GameObject.Find("Player");
    Transform target = FindObjectOfType<Enemy>().transform;
}
```

✅ **正确做法：在 Awake/Start 中缓存引用**
```csharp
private GameObject player;
private Transform target;

void Start() {
    player = GameObject.Find("Player");
    target = FindObjectOfType<Enemy>().transform;
}

void Update() {
    // 使用缓存的引用
}
```

❌ **避免在 Update 中频繁调用 GetComponent**
```csharp
// 错误示例
void Update() {
    GetComponent<Rigidbody>().velocity = Vector3.zero;
    GetComponent<Animator>().SetBool("isRunning", true);
}
```

✅ **正确做法：缓存组件引用**
```csharp
private Rigidbody rb;
private Animator animator;

void Awake() {
    rb = GetComponent<Rigidbody>();
    animator = GetComponent<Animator>();
}

void Update() {
    rb.velocity = Vector3.zero;
    animator.SetBool("isRunning", true);
}
```

❌ **避免在 Update 中进行高开销计算**
```csharp
// 错误示例
void Update() {
    float distance = Vector3.Distance(transform.position, target.position);
    if (distance < 10f) {
        // 执行逻辑
    }
}
```

✅ **正确做法：使用平方距离比较**
```csharp
void Update() {
    float sqrDistance = (transform.position - target.position).sqrMagnitude;
    if (sqrDistance < 100f) { // 10 * 10
        // 执行逻辑
    }
}
```

### 1.2 字符串操作优化

❌ **避免频繁的字符串拼接**
```csharp
// 错误示例
void Update() {
    string log = "Position: " + transform.position + " Time: " + Time.time;
    Debug.Log(log);
}
```

✅ **正确做法：使用 StringBuilder 或字符串插值**
```csharp
void Update() {
    Debug.Log($"Position: {transform.position} Time: {Time.time}");
}

// 或者对于复杂拼接
StringBuilder sb = new StringBuilder();
sb.Append("Position: ").Append(transform.position);
sb.Append(" Time: ").Append(Time.time);
Debug.Log(sb.ToString());
```

### 1.3 内存分配优化

❌ **避免在 Update 中创建新对象**
```csharp
// 错误示例
void Update() {
    Vector3 newPos = new Vector3(x, y, z);
    List<GameObject> enemies = new List<GameObject>();
}
```

✅ **正确做法：重用对象或使用对象池**
```csharp
private Vector3 cachedPosition;
private List<GameObject> enemies = new List<GameObject>();

void Update() {
    cachedPosition.Set(x, y, z);
    enemies.Clear(); // 重用列表
    // 填充 enemies
}
```

❌ **避免过度使用 LINQ（在性能关键代码中）**
```csharp
// 错误示例 - 在 Update 中使用 LINQ
void Update() {
    var activeEnemies = enemies.Where(e => e.activeSelf).ToList();
    var closestEnemy = enemies.OrderBy(e => Vector3.Distance(transform.position, e.transform.position)).First();
}
```

✅ **正确做法：使用传统循环**
```csharp
void Update() {
    activeEnemies.Clear();
    foreach (var enemy in enemies) {
        if (enemy.activeSelf) {
            activeEnemies.Add(enemy);
        }
    }
}
```

### 1.4 协程使用

✅ **正确使用协程**
```csharp
// 缓存 WaitForSeconds 避免重复分配
private WaitForSeconds waitTime = new WaitForSeconds(0.5f);

IEnumerator RepeatAction() {
    while (true) {
        DoSomething();
        yield return waitTime; // 重用
    }
}
```

❌ **避免协程中的常见错误**
```csharp
// 错误示例
IEnumerator BadCoroutine() {
    while (true) {
        yield return new WaitForSeconds(0.5f); // 每次都创建新对象
    }
}
```

## 2. 内存管理规则

### 2.1 对象池模式

✅ **对频繁创建/销毁的对象使用对象池**
```csharp
public class BulletPool : MonoBehaviour {
    [SerializeField] private GameObject bulletPrefab;
    [SerializeField] private int poolSize = 20;

    private Queue<GameObject> pool = new Queue<GameObject>();

    void Start() {
        for (int i = 0; i < poolSize; i++) {
            GameObject bullet = Instantiate(bulletPrefab);
            bullet.SetActive(false);
            pool.Enqueue(bullet);
        }
    }

    public GameObject GetBullet() {
        if (pool.Count > 0) {
            GameObject bullet = pool.Dequeue();
            bullet.SetActive(true);
            return bullet;
        }
        return Instantiate(bulletPrefab);
    }

    public void ReturnBullet(GameObject bullet) {
        bullet.SetActive(false);
        pool.Enqueue(bullet);
    }
}
```

### 2.2 资源加载和卸载

✅ **确保资源加载和卸载配对**
```csharp
private GameObject loadedPrefab;

void LoadAsset() {
    loadedPrefab = Resources.Load<GameObject>("Prefabs/Enemy");
}

void OnDestroy() {
    if (loadedPrefab != null) {
        Resources.UnloadAsset(loadedPrefab);
    }
}
```

### 2.3 事件订阅

❌ **内存泄漏风险：未取消事件订阅**
```csharp
// 错误示例
void Start() {
    EventManager.OnPlayerDeath += HandlePlayerDeath;
}
// 没有取消订阅！
```

✅ **正确做法：在 OnDestroy 中取消订阅**
```csharp
void OnEnable() {
    EventManager.OnPlayerDeath += HandlePlayerDeath;
}

void OnDisable() {
    EventManager.OnPlayerDeath -= HandlePlayerDeath;
}
```

## 3. Unity 最佳实践

### 3.1 MonoBehaviour 生命周期

✅ **正确的执行顺序理解**
```
Awake() → OnEnable() → Start() → FixedUpdate() → Update() → LateUpdate() → OnDisable() → OnDestroy()
```

**使用建议：**
- `Awake()`: 初始化内部引用，不依赖其他对象
- `Start()`: 初始化需要其他对象的逻辑
- `OnEnable()/OnDisable()`: 事件订阅/取消订阅
- `FixedUpdate()`: 物理相关操作
- `Update()`: 每帧逻辑
- `LateUpdate()`: 摄像机跟随等需要在 Update 之后的操作

### 3.2 序列化

✅ **正确使用 SerializeField**
```csharp
public class Player : MonoBehaviour {
    // 私有字段在 Inspector 中可见
    [SerializeField] private float moveSpeed = 5f;

    // 公共字段自动序列化（不推荐，除非需要外部访问）
    public int health = 100;

    // 使用属性暴露只读访问
    public float MoveSpeed => moveSpeed;
}
```

❌ **避免序列化不必要的字段**
```csharp
// 错误示例
public class BadExample : MonoBehaviour {
    public Rigidbody rb; // 应该通过 GetComponent 获取
    public List<string> debugLogs; // 不应该序列化调试数据
}
```

### 3.3 ScriptableObject

✅ **用于共享数据和配置**
```csharp
[CreateAssetMenu(fileName = "WeaponData", menuName = "Game/Weapon Data")]
public class WeaponData : ScriptableObject {
    public string weaponName;
    public int damage;
    public float fireRate;
    public GameObject projectilePrefab;
}
```

### 3.4 Prefab 引用

✅ **正确处理 Prefab 引用**
```csharp
public class Spawner : MonoBehaviour {
    [SerializeField] private GameObject enemyPrefab; // Inspector 引用

    void SpawnEnemy() {
        GameObject enemy = Instantiate(enemyPrefab, transform.position, Quaternion.identity);
        // 设置父对象保持层级清晰
        enemy.transform.SetParent(transform);
    }
}
```

## 4. 代码质量规则

### 4.1 命名规范

✅ **遵循 Unity C# 命名约定**
```csharp
// PascalCase: 类名、公共成员、方法
public class PlayerController : MonoBehaviour {
    // camelCase: 私有字段（带下划线前缀可选）
    private float moveSpeed;
    private Rigidbody rb;

    // PascalCase: 公共属性
    public int Health { get; private set; }

    // PascalCase: 方法
    public void TakeDamage(int damage) { }

    // PascalCase: 常量
    private const int MaxHealth = 100;
}
```

### 4.2 单一职责原则

✅ **每个类只负责一个功能**
```csharp
// 好的设计：职责分离
public class PlayerMovement : MonoBehaviour { }
public class PlayerHealth : MonoBehaviour { }
public class PlayerAttack : MonoBehaviour { }
```

❌ **避免过大的类**
```csharp
// 不好的设计：一个类做所有事情
public class Player : MonoBehaviour {
    // 移动、战斗、UI、库存、等级系统... 全在一个类中
}
```

### 4.3 注释质量

✅ **为公共 API 添加 XML 文档注释**
```csharp
/// <summary>
/// 对玩家造成伤害
/// </summary>
/// <param name="damage">伤害值</param>
/// <param name="damageType">伤害类型</param>
/// <returns>是否成功造成伤害</returns>
public bool TakeDamage(int damage, DamageType damageType) {
    // 实现
}
```

### 4.4 错误处理

✅ **进行适当的空检查和边界检查**
```csharp
public void SetTarget(Transform newTarget) {
    if (newTarget == null) {
        Debug.LogWarning("尝试设置空目标");
        return;
    }

    target = newTarget;
}

public void DealDamage(int damage) {
    if (damage < 0) {
        Debug.LogError($"伤害值不能为负数: {damage}");
        return;
    }

    health -= damage;
}
```

## 5. Unity 2022.3+ 特性

### 5.1 新输入系统

✅ **使用 Input System Package**
```csharp
using UnityEngine.InputSystem;

public class PlayerInput : MonoBehaviour {
    private PlayerInputActions inputActions;

    void Awake() {
        inputActions = new PlayerInputActions();
    }

    void OnEnable() {
        inputActions.Player.Enable();
        inputActions.Player.Jump.performed += OnJump;
    }

    void OnDisable() {
        inputActions.Player.Jump.performed -= OnJump;
        inputActions.Player.Disable();
    }

    private void OnJump(InputAction.CallbackContext context) {
        // 跳跃逻辑
    }
}
```

### 5.2 URP/HDRP

✅ **正确配置渲染管线**
```csharp
// 检查当前渲染管线
#if UNITY_PIPELINE_URP
using UnityEngine.Rendering.Universal;
#endif

public class RenderingSettings : MonoBehaviour {
    void Start() {
        #if UNITY_PIPELINE_URP
        var urpAsset = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
        if (urpAsset != null) {
            // URP 特定设置
        }
        #endif
    }
}
```

### 5.3 Job System 和 Burst

✅ **使用 Jobs 进行并行计算**
```csharp
using Unity.Jobs;
using Unity.Collections;
using Unity.Burst;

[BurstCompile]
struct VelocityJob : IJobParallelFor {
    public NativeArray<Vector3> velocities;
    public float deltaTime;

    public void Execute(int index) {
        velocities[index] += Vector3.down * deltaTime;
    }
}
```

## 6. 常见反模式

### 6.1 避免使用 SendMessage

❌ **不推荐：SendMessage 性能差且不类型安全**
```csharp
gameObject.SendMessage("TakeDamage", 10);
```

✅ **推荐：使用直接引用或事件系统**
```csharp
// 方式1：直接引用
healthComponent.TakeDamage(10);

// 方式2：事件系统
OnDamageEvent?.Invoke(10);
```

### 6.2 避免使用 Camera.main 在循环中

❌ **性能问题**
```csharp
void Update() {
    Camera cam = Camera.main; // 每帧查找
}
```

✅ **缓存引用**
```csharp
private Camera mainCamera;

void Start() {
    mainCamera = Camera.main;
}
```

### 6.3 避免空字符串比较

❌ **低效**
```csharp
if (name == "") { }
```

✅ **推荐**
```csharp
if (string.IsNullOrEmpty(name)) { }
// 或
if (name.Length == 0) { }
```

## 7. 审查检查清单

每次审查时，按以下清单逐项检查：

- [ ] 没有在 Update 中使用 Find/FindObjectOfType
- [ ] 组件引用已缓存
- [ ] 字符串操作已优化
- [ ] 使用对象池管理频繁创建的对象
- [ ] 事件订阅在 OnDisable/OnDestroy 中取消
- [ ] 命名符合 Unity 规范
- [ ] 适当的错误处理和空检查
- [ ] 类的职责单一且清晰
- [ ] 公共 API 有文档注释
- [ ] 正确使用 MonoBehaviour 生命周期
- [ ] SerializeField 使用合理
- [ ] 协程正确使用（缓存 WaitForSeconds）
- [ ] 没有不必要的内存分配
- [ ] 物理操作在 FixedUpdate 中
- [ ] 资源加载和卸载配对

## 8. 性能分析建议

当发现潜在性能问题时，建议：

1. 使用 Unity Profiler 验证
2. 测量实际影响（FPS、内存）
3. 提供具体的优化建议
4. 标注优先级（Critical/Warning/Suggestion）
