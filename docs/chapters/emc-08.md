# 条款 8　优先选用 nullptr，而非 0 和 NULL {#emc-08}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 8</div>
<div class="chap-meta"><span>约 1642 字</span><span>阅读约 4 分钟</span><span>9 个代码块</span></div>

!!! abstract "本条要点"
    字面量 `0` 和宏 `NULL` 都不是指针类型，把它们传给指针形参只是靠「退而求其次」的解释，因此在重载决议中会选出整型重载，在模板中会被推导为整型。`nullptr` 的类型是 `std::nullptr_t`，它隐式转换为所有裸指针类型，却绝不被视为整型。所以凡是需要表示空指针的地方都应当用 `nullptr`；同时应避免在整型和指针类型上重载。

事情是这样的：字面量 `0` 是 `int`，不是指针。如果 C++ 发现 `0` 出现在只能使用指针的语境中，它会不情不愿地把 `0` 解释为空指针，但那只是一种退而求其次的做法。C++ 的基本策略是：`0` 是 `int`，不是指针。

实际说来，`NULL` 也是如此。`NULL` 的情形在细节上有些不确定，因为标准允许实现给 `NULL` 一个 `int` 之外的整型（例如 `long`）。这并不常见，但关系不大，因为这里的问题不在于 `NULL` 的确切类型，而在于 `0` 和 `NULL` 都不具备指针类型。

在 C++98 中，这一点的主要含义是：在指针类型和整型上重载可能带来意外。把 `0` 或 `NULL` 传给这样的重载，永远不会调用指针版本：

```cpp
void f(int);     // f 的三个重载
void f(bool);
void f(void*);
f(0);            // 调用 f(int)，而不是 f(void*)
f(NULL);         // 也许编译不过，但通常会调用
                 // f(int)，绝不会调用 f(void*)
```

`f(NULL)` 行为的不确定性，反映的是标准在 `NULL` 类型上给实现的回旋余地。如果 `NULL` 被定义为比如 `0L`（即 `long` 类型的 `0`），这次调用就是有歧义的，因为从 `long` 到 `int`、从 `long` 到 `bool`、以及从 `0L` 到 `void*` 的转换被认为同样好。这次调用有趣的地方在于，源码的*表面*含义（「我用 `NULL`——空指针——调用 `f`」）与它的*实际*含义（「我用某种整数——而不是空指针——调用 `f`」）相互矛盾。正是这种反直觉的行为，催生了给 C++98 程序员的指导原则：避免在指针类型和整型上重载。这条原则在 C++11 中依然有效，因为尽管本条款给出了建议，仍可能有开发者继续使用 `0` 和 `NULL`，即便 `nullptr` 是更好的选择。

`nullptr` 的优势在于它不具备整型。老实说，它也不具备指针类型，但你可以把它看成「所有类型的指针」。`nullptr` 的实际类型是 `std::nullptr_t`，而 `std::nullptr_t` 的定义本身就是一个绝妙的循环定义：它就是 `nullptr` 的类型。`std::nullptr_t` 隐式转换为所有裸指针类型，正是这一点让 `nullptr` 表现得仿佛是所有类型的指针。

用 `nullptr` 调用重载函数 `f`，调用的是 `void*` 版本（即指针版本），因为 `nullptr` 无论如何都不能被视为整型：

```cpp
f(nullptr);      // 调用 f(void*) 重载
```

因此，用 `nullptr` 取代 `0` 或 `NULL` 可以避开重载决议的意外，但这并非它唯一的优点。它还能提升代码的清晰度，在涉及 `auto` 变量时尤其如此。例如，假设你在某个代码库中看到：

```cpp
auto result = findRecord( /* 实参 */ );
if (result == 0) {
    …
}
```

要是你碰巧不知道（或不容易查清）`findRecord` 返回什么，就很难判断 `result` 是指针类型还是整型。毕竟，`0`（`result` 所比较的对象）两种解释都说得通。另一方面，如果你看到的是下面这样，

```cpp
auto result = findRecord( /* 实参 */ );
if (result == nullptr) {
    …
}
```

那就没有歧义了：`result` 必定是指针类型。

一旦模板登场，`nullptr` 的光芒就格外耀眼。假设你有一些函数，只有当相应的互斥量已经加锁时才应该被调用。每个函数接受不同种类的指针：

```cpp
int f1(std::shared_ptr<Widget> spw);      // 只有在相应的
double f2(std::unique_ptr<Widget> upw);   // 互斥量已加锁时
bool f3(Widget* pw);                      // 才调用这些函数
```

想要传递空指针的调用代码可能写成这样：

```cpp
std::mutex f1m, f2m, f3m;      // f1、f2 和 f3 对应的互斥量
using MuxGuard =               // C++11 的 typedef，见条款 9
    std::lock_guard<std::mutex>;
…
{
    MuxGuard g(f1m);           // 为 f1 锁定互斥量
    auto result = f1(0);       // 传 0 给 f1 作空指针
}                              // 解锁互斥量
…
{
    MuxGuard g(f2m);           // 为 f2 锁定互斥量
    auto result = f2(NULL);    // 传 NULL 给 f2 作空指针
}                              // 解锁互斥量
…
{
    MuxGuard g(f3m);           // 为 f3 锁定互斥量
    auto result = f3(nullptr); // 传 nullptr 给 f3 作空指针
}                              // 解锁互斥量
```

这段代码中前两处调用没有使用 `nullptr`，这令人遗憾，但代码毕竟能工作，这一点也还算有点价值。然而，调用代码中反复出现的模式——锁定互斥量、调用函数、解锁互斥量——就不仅仅是令人遗憾了，而是令人不安。这种源码重复正是模板本应避免的事情之一，所以让我们把这个模式模板化：

```cpp
template<typename FuncType,
         typename MuxType,
         typename PtrType>
auto lockAndCall(FuncType func,
                 MuxType& mutex,
                 PtrType ptr) -> decltype(func(ptr))
{
    MuxGuard g(mutex);
    return func(ptr);
}
```

如果这个函数的返回类型（`auto` `…` `->` `decltype(func(ptr)`）让你挠头，那就对你的脑袋好一点，翻到条款 3 看看究竟是怎么回事。在那里你会看到，在 C++14 中这个返回类型可以简化为简单的 `decltype(auto)`：

```cpp
template<typename FuncType,
         typename MuxType,
         typename PtrType>
decltype(auto) lockAndCall(FuncType func,    // C++14
                           MuxType& mutex,
                           PtrType ptr)
{
    MuxGuard g(mutex);
    return func(ptr);
}
```

有了 `lockAndCall` 模板（两个版本任一即可），调用者就可以写出这样的代码：

```cpp
auto result1 = lockAndCall(f1, f1m, 0);         // 错误！
…
auto result2 = lockAndCall(f2, f2m, NULL);      // 错误！
…
auto result3 = lockAndCall(f3, f3m, nullptr);   // 没问题
```

嗯，代码是写得出来，但正如注释所示，三种情形中有两种编译不过。第一次调用的问题在于：当 `0` 传给 `lockAndCall` 时，模板类型推导开始发挥作用以确定它的类型。`0` 的类型现在是、过去是、将来也永远是 `int`，所以在此次 `lockAndCall` 调用的实例化中，形参 `ptr` 的类型就是 `int`。不幸的是，这意味着在 `lockAndCall` 内部调用 `func` 时，传入的是一个 `int`，而它无法与 `f1` 所期望的 `std::shared_ptr<Widget>` 形参兼容。调用 `lockAndCall` 时传入的 `0` 本意是表示空指针，实际传进去的却是一个普普通通的 `int`。试图把这个 `int` 当作 `std::shared_ptr<Widget>` 传给 `f1`，就是类型错误。用 `0` 调用 `lockAndCall` 之所以失败，是因为在模板内部，一个 `int` 被传给了要求 `std::shared_ptr<Widget>` 的函数。

关于 `NULL` 那次调用的分析与上面基本相同。当 `NULL` 传给 `lockAndCall` 时，形参 `ptr` 被推导为某个整型；当 `ptr`——一个 `int` 或类似 `int` 的类型——被传给期望 `std::unique_ptr<Widget>` 的 `f2` 时，就发生了类型错误。

相比之下，涉及 `nullptr` 的调用毫无问题。当 `nullptr` 传给 `lockAndCall` 时，`ptr` 的类型被推导为 `std::nullptr_t`。当 `ptr` 传给 `f3` 时，存在从 `std::nullptr_t` 到 `Widget*` 的隐式转换，因为 `std::nullptr_t` 可以隐式转换为所有指针类型。

当你想指代空指针时，模板类型推导会为 `0` 和 `NULL` 推导出「错误」的类型（即它们的真实类型，而不是它们作为空指针表示的那层退而求其次的含义），这是应当用 `nullptr` 取代 `0` 或 `NULL` 的最有说服力的理由。有了 `nullptr`，模板就不再构成特殊的挑战。再加上 `nullptr` 不会遭遇 `0` 和 `NULL` 容易碰上的重载决议意外，理由已经无懈可击。当你想指代空指针时，请用 `nullptr`，而不是 `0` 或 `NULL`。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 优先选用 `nullptr`，而非 `0` 和 `NULL`。
    - 避免在整型和指针类型上重载。
