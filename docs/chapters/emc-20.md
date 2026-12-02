# 条款 20　对于类似 std::shared_ptr 且可能悬空的指针，使用 std::weak_ptr {#emc-20}

<div class="chap-en">卷二《Effective Modern C++》 · 第 4 章 智能指针 · Item 20</div>
<div class="chap-meta"><span>约 2217 字</span><span>阅读约 5 分钟</span><span>8 个代码块</span></div>

!!! abstract "本条要点"
    `std::weak_ptr` 像 `std::shared_ptr` 一样指向共享对象，却不影响其引用计数，因此它无法直接知道自己指向的对象是否还在，只能借助过期（expired）检测来发现悬空。它既不能解引用也不能判空，全部用处都体现在「用 `std::weak_ptr` 构造 `std::shared_ptr`」这一操作上：`lock` 在对象已销毁时返回空指针，而 `std::shared_ptr` 的构造函数此时抛出 `std::bad_weak_ptr`。缓存、观察者列表和打破 `std::shared_ptr` 的循环是它的三个典型场景。

说来矛盾，有一种智能指针（smart pointer）会很方便：它表现得像 `std::shared_ptr`（见条款 19），却不参与所指资源的共享所有权（shared ownership）。换句话说，一个像 `std::shared_ptr` 那样、但不影响对象引用计数（reference count）的指针。这类智能指针得应付 `std::shared_ptr` 从不需要担心的问题：它所指的对象可能已经被销毁。真正聪明的智能指针会通过跟踪自己何时悬空（dangle）来处理这个问题，也就是跟踪它本该指向的对象何时不再存在。`std::weak_ptr` 正是这种智能指针。

你也许在想，`std::weak_ptr` 能有什么用。等你审视 `std::weak_ptr` 的 API，多半会更疑惑。它看上去一点都不聪明。`std::weak_ptr` 既不能被解引用，也不能做空值检测。这是因为 `std::weak_ptr` 并不是独立的智能指针，它是对 `std::shared_ptr` 的一种增强。

这种关系从诞生之时就开始了。`std::weak_ptr` 通常由 `std::shared_ptr` 创建。它们指向与初始化它们的 `std::shared_ptr` 相同的地方，但不影响所指向对象的引用计数：

```cpp
auto spw =                                  // spw 构造完成之后，
    std::make_shared<Widget>();             // 所指 Widget 的引用
                                            // 计数（RC）为 1。（
                                            // std::make_shared 的
                                            // 信息见条款 21。）
…
std::weak_ptr<Widget> wpw(spw);             // wpw 指向与 spw 相同
                                            // 的 Widget。RC 仍为 1
…
spw = nullptr;                              // RC 变为 0，
                                            // Widget 被销毁。
                                            // wpw 现在悬空
```

悬空的 `std::weak_ptr` 被称为已过期（expired）。你可以直接检测：

```cpp
if (wpw.expired()) …                        // 如果 wpw 不指向
                                            // 任何对象……
```

但通常你想要的是：检查 `std::weak_ptr` 是否已过期，若尚未过期（即没有悬空），就访问它所指向的对象。这说起来容易，做起来难。因为 `std::weak_ptr` 缺少解引用操作，这样的代码根本写不出来。即便写得出来，把检查和解引用分开也会引入竞态条件（race condition）：在调用 `expired` 和解引用动作之间，另一个线程可能重新赋值或销毁最后一个指向该对象的 `std::shared_ptr`，从而使那个对象被销毁。这种情况下，你的解引用会产生未定义行为（undefined behavior）。

你需要的是一个原子操作：检查 `std::weak_ptr` 是否已过期，若未过期，就让你访问它所指向的对象。做法是从 `std::weak_ptr` 创建 `std::shared_ptr`。这种操作有两种形式，取决于当你试图从 `std::weak_ptr` 创建 `std::shared_ptr` 而该 `std::weak_ptr` 已过期时，你希望发生什么。一种形式是 `std::weak_ptr::lock`，它返回一个 `std::shared_ptr`。如果 `std::weak_ptr` 已过期，这个 `std::shared_ptr` 为空：

```cpp
std::shared_ptr<Widget> spw1 = wpw.lock();  // 如果 wpw 已过期，
                                            // spw1 为空
auto spw2 = wpw.lock();                     // 同上，
                                            // 但使用 auto
```

另一种形式是以 `std::weak_ptr` 为实参的 `std::shared_ptr` 构造函数。这种情况下，如果 `std::weak_ptr` 已过期，就会抛出异常：

```cpp
std::shared_ptr<Widget> spw3(wpw);          // 如果 wpw 已过期，
                                            // 抛出 std::bad_weak_ptr
```

但你多半仍在疑惑 `std::weak_ptr` 到底怎么有用。设想一个工厂函数（factory function），它根据唯一 ID 生成指向只读对象的智能指针。按照条款 18 关于工厂函数返回类型的建议，它返回 `std::unique_ptr`：

```cpp
std::unique_ptr<const Widget> loadWidget(WidgetID id);
```

如果 `loadWidget` 是代价高昂的调用（例如因为它要执行文件或数据库 I/O），而 ID 又经常被重复使用，那么一个合理的优化是写一个函数，做 `loadWidget` 所做的事，同时缓存（cache）其结果。不过，把曾经请求过的每个 `Widget` 都塞进缓存，本身也会带来性能问题，所以另一个合理的优化是：当缓存的 `Widget` 不再被使用时销毁它们。

对这个带缓存的工厂函数来说，`std::unique_ptr` 返回类型并不合适。调用方当然应该收到指向缓存对象的智能指针，也当然应该由调用方决定这些对象的生存期，但缓存本身同样需要指向这些对象的指针。缓存里的指针必须能察觉自己何时悬空，因为当工厂的客户用完工厂返回的对象后，那个对象会被销毁，对应的缓存条目就会悬空。因此，缓存中的指针应当是 `std::weak_ptr`，即能够察觉自己何时悬空的指针。这意味着工厂的返回类型应当是 `std::shared_ptr`，因为只有当对象的生存期由 `std::shared_ptr` 管理时，`std::weak_ptr` 才能察觉自己何时悬空。

下面是一个快速而粗糙的 `loadWidget` 缓存版实现：

```cpp
std::shared_ptr<const Widget> fastLoadWidget(WidgetID id)
{
    static std::unordered_map<WidgetID,
                              std::weak_ptr<const Widget>> cache;
    auto objPtr = cache[id].lock();         // objPtr 是指向缓存对象
                                            // 的 std::shared_ptr（
                                            // 如果对象不在缓存中，
                                            // 则为空）
    if (!objPtr) {                          // 如果不在缓存中，
        objPtr = loadWidget(id);            // 加载它
        cache[id] = objPtr;                 // 缓存它
    }
    return objPtr;
}
```

这个实现使用了 C++11 的哈希表容器之一（`std::unordered_map`），不过没有展示同样必须存在的 `WidgetID` 哈希函数和相等比较函数。

`fastLoadWidget` 的实现忽略了一个事实：缓存可能积累已过期的 `std::weak_ptr`，它们对应的是不再被使用（因而已被销毁）的 `Widget`。这个实现可以改进，但与其把时间花在对理解 `std::weak_ptr` 没有额外启发的问题上，不如考虑第二个用例：观察者（Observer）设计模式。这个模式的主要组件是主题（subject，状态可能变化的对象）和观察者（observer，状态变化发生时需要被通知的对象）。在多数实现中，每个主题都含有一个数据成员，保存指向其观察者的指针。这让主题可以轻松发出状态变化通知。主题无意控制其观察者的生存期（即它们何时被销毁），但它非常在意：一旦某个观察者被销毁，主题不会在此之后试图访问它。一种合理的设计是让每个主题持有一个容器，里面存放指向其观察者的 `std::weak_ptr`，这样主题在使用某个指针之前就能判断它是否悬空。

作为 `std::weak_ptr` 用途的最后一个例子，设想一个含有对象 `A`、`B`、`C` 的数据结构，其中 `A` 和 `C` 共享对 `B` 的所有权，因此各自持有指向 `B` 的 `std::shared_ptr`：

```cpp
                std::shared_ptr             std::shared_ptr
        A ──────────────────────► B ◄────────────────────── C
```

假设还希望有一个从 `B` 指回 `A` 的指针。这个指针应该是什么类型？

```cpp
                std::shared_ptr             std::shared_ptr
        A ──────────────────────► B ◄────────────────────── C

                                  ???
```

有三种选择：

- 裸指针。用这种做法，如果 `A` 被销毁，而 `C` 仍指向 `B`，`B` 里就会含有一个指向 `A` 的指针，它会悬空。`B` 无法察觉这一点，于是可能无意中解引用该悬空指针。那会产生未定义行为。

- 一个 `std::shared_ptr`。这种设计下，`A` 和 `B` 各自含有指向对方的 `std::shared_ptr`。由此形成的 `std::shared_ptr` 循环（`A` 指向 `B`，`B` 指向 `A`）会使 `A` 和 `B` 都无法被销毁。即使 `A` 和 `B` 从程序的其他数据结构已不可达（例如因为 `C` 不再指向 `B`），两者的引用计数仍为 1。一旦如此，实际上 `A` 和 `B` 就已被泄漏：程序无法访问它们，它们的资源却永远不会被回收。

- 一个 `std::weak_ptr`。这能同时避免上述两个问题。如果 `A` 被销毁，`B` 指回它的指针会悬空，但 `B` 能够察觉。此外，尽管 `A` 和 `B` 互相指向，`B` 的指针不会影响 `A` 的引用计数，因此当不再有 `std::shared_ptr` 指向 `A` 时，它无法阻止 `A` 被销毁。

使用 `std::weak_ptr` 显然是三者中最好的选择。不过值得注意的是，需要借助 `std::weak_ptr` 打破潜在的 `std::shared_ptr` 循环的场合并不太常见。在严格层次化的数据结构（如树）中，子节点通常只由其父节点拥有。父节点被销毁时，子节点也应被销毁。因此，从父到子的链接通常最好用 `std::unique_ptr` 表示。从子到父的反向链接可以安全地用裸指针实现，因为子节点的生存期绝不应长于父节点。这样就不存在子节点解引用悬空父指针的风险。

当然，并非所有基于指针的数据结构都是严格层次化的；遇到这种情况时，以及在缓存、观察者列表实现之类的场景中，知道 `std::weak_ptr` 随时可用是件好事。

从效率角度看，`std::weak_ptr` 的情况与 `std::shared_ptr` 基本相同。`std::weak_ptr` 对象与 `std::shared_ptr` 对象大小相同，它们使用与 `std::shared_ptr` 相同的控制块（control block，见条款 19），而构造、析构、赋值等操作都涉及原子性的引用计数操作。这大概会让你惊讶，因为我在本条开头写过：`std::weak_ptr` 不参与引用计数。只是那并不完全是我的原话。我写的是：`std::weak_ptr` 不参与对象的共享所有权，因此不影响所指对象的引用计数。控制块里其实还有第二个引用计数，而 `std::weak_ptr` 操作的正是这第二个引用计数。细节请继续读条款 21。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 对于类似 `std::shared_ptr` 且可能悬空的指针，使用 `std::weak_ptr`。
    - `std::weak_ptr` 的潜在用例包括缓存、观察者列表，以及防止 `std::shared_ptr` 形成循环。
