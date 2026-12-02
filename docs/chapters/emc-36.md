# 条款 36　若异步执行是必需的，请指定 std::launch::async {#emc-36}

<div class="chap-en">卷二《Effective Modern C++》 · 第 7 章 并发 API · Item 36</div>
<div class="chap-meta"><span>约 1878 字</span><span>阅读约 4 分钟</span><span>9 个代码块</span></div>

!!! abstract "本条要点"
    `std::async` 的默认发射策略是 `std::launch::async | std::launch::deferred` 的按位或，这意味着任务可能异步运行，也可能推迟到 `get`/`wait` 被调用时才在当前线程同步运行，甚至可能永不运行。这种灵活性会与 `thread_local` 变量以及基于超时的 `wait` 循环冲突，还可能让循环永不终止。若异步执行是必需的，就显式传入 `std::launch::async`；可以照 `reallyAsync` 的样子把它封装成一个便利函数。

当你调用 `std::async` 来执行一个函数（或其他可调用对象）时，你通常是想异步地运行该函数。但这并不一定是你在要求 `std::async` 做的事。你真正要求的是：按照某个 `std::async` 发射策略（launch policy）来运行该函数。标准中有两种策略，各由 `std::launch` 限定作用域的 `enum` 中的一个枚举量表示。（关于限定作用域的 `enum`，见条款 10。）假定把函数 `f` 传给 `std::async` 执行，

- `std::launch::async` 发射策略意味着 `f` 必须以异步方式运行，即在不同的线程上运行。
- `std::launch::deferred` 发射策略意味着只有当对 `std::async` 返回的 future 调用 `get` 或 `wait` 时，`f` 才可能运行。也就是说，`f` 的执行被推迟（deferred），直到发生这样的调用。当 `get` 或 `wait` 被调用时，`f` 将同步执行，即调用者会阻塞，直到 `f` 运行完毕。如果 `get` 和 `wait` 都没有被调用，`f` 将永远不会运行。

> 脚注 2：这是简化说法。真正要紧的不是在哪个 future 上调用 `get` 或 `wait`，而是该 future 所指的共享状态（shared state）。（条款 38 讨论 future 与共享状态之间的关系。）由于 `std::future` 支持移动，也可用来构造 `std::shared_future`，而 `std::shared_future` 可以被复制，所以，那个指向「把 `f` 传给 `std::async` 的调用」所产生的共享状态的 future 对象，很可能与 `std::async` 返回的那个不同。不过这话说起来太绕，所以常见的做法是含糊一下，直接说在 `std::async` 返回的 future 上调用 `get` 或 `wait`。

也许出人意料的是，`std::async` 的默认发射策略——即你没有明确指定时它采用的那个——并不属于上面两种之一。相反，它是这两者按位或在一起的结果。下面两次调用含义完全相同：

```cpp
auto fut1 = std::async(f);                     // 使用默认发射
                                               // 策略运行 f
auto fut2 = std::async(std::launch::async |    // 以异步或推迟
                       std::launch::deferred,  // 的方式运行 f
                       f);
```

因此，默认策略允许 `f` 或者异步、或者同步地运行。正如条款 35 指出的，这种灵活性使得 `std::async` 和标准库的线程管理组件能够承担起线程的创建与销毁、避免超订以及负载均衡的责任。正是这类东西让用 `std::async` 进行并发编程如此方便。

但是，使用带默认发射策略的 `std::async` 有一些有趣的含意。假设有一个线程 `t` 执行下面这条语句，

```cpp
auto fut = std::async(f);   // 使用默认发射策略运行 f
```

- 无法预料 `f` 是否会与 `t` 并发运行，因为 `f` 可能被安排为推迟执行。
- 无法预料 `f` 是否在不同于对 `fut` 调用 `get` 或 `wait` 的那个线程上运行。如果那个线程就是 `t`，其含意便是：无法预料 `f` 是否在不同于 `t` 的线程上运行。
- 甚至可能无法预料 `f` 究竟会不会运行，因为无法保证穿过程序的每一条路径上都会对 `fut` 调用 `get` 或 `wait`。

默认发射策略在调度上的灵活性，与 `thread_local` 变量的使用常常配合得很糟，因为这意味着：如果 `f` 读取或写入这种线程局部存储（thread-local storage，TLS），就无法预料会访问到哪个线程的变量：

```cpp
auto fut = std::async(f);   // 为 f 准备的 TLS 可能属于
                            // 独立线程，也可能属于对
                            // fut 调用 get 或 wait 的
                            // 线程
```

它还会影响基于超时的 `wait` 循环，因为对一个被推迟的任务（见条款 35）调用 `wait_for` 或 `wait_until` 会返回 `std::launch::deferred` 这个值。这意味着下面这个看似最终会终止的循环，实际上可能永远运行下去：

```cpp
using namespace std::literals;      // 为了 C++14 的时长
                                    // 后缀；见条款 34
void f()                            // f 睡眠 1 秒，
{                                   // 然后返回
    std::this_thread::sleep_for(1s);
}
auto fut = std::async(f);           // 以异步方式（概念上）
                                    // 运行 f
while (fut.wait_for(100ms) !=       // 循环直到 f 运行
       std::future_status::ready)   // 完毕……
{                                   // 但这也许永远不会发生！
    …
}
```

如果 `f` 与调用 `std::async` 的线程并发运行（即如果为 `f` 选定的发射策略是 `std::launch::async`），这里就没有问题（假定 `f` 最终会结束），但如果 `f` 被推迟，`fut.wait_for` 就会总是返回 `std::future_status::deferred`。这个值永远不会等于 `std::future_status::ready`，所以循环永远不会终止。

这类 bug 在开发和单元测试期间很容易被忽视，因为它可能只在重负载之下才显现。重负载正是把机器推向超订或线程耗尽的那些条件，而在那种时候，任务最有可能被推迟。毕竟，如果硬件没有受到超订或线程耗尽的威胁，运行期系统就没有理由不把该任务调度为并发执行。

修复办法很简单：只需检查与 `std::async` 调用相对应的 future，看任务是否被推迟；如果是，就避免进入基于超时的循环。不幸的是，没有直接的办法询问一个 future 它的任务是否被推迟。你只能调用一个基于超时的函数——诸如此类的函数比如 `wait_for`。在这种情况下，你其实并不想等待什么，你只是想看看返回值是否为 `std::future_status::deferred`，所以，请忍住对这种必要绕弯子的轻微怀疑，用零超时去调用 `wait_for`：

```cpp
auto fut = std::async(f);                       // 同上
if (fut.wait_for(0s) ==                         // 若任务是
    std::future_status::deferred)               // 推迟的……
{
    …                                           // ……对 fut 使用 wait
                                                // 或 get，以同步方式
} else {                                        // 调用 f
                                                // 任务未推迟
    while (fut.wait_for(100ms) !=               // 不可能无限
           std::future_status::ready) {         // 循环（假定
                                                // f 会完成）
        …                                       // 任务既未推迟也未
                                                // 就绪，所以并发地
                                                // 去做别的事，直到
                                                // 它就绪
    }
    …                                           // fut 已就绪
}
```

这些考量的要点是：只要满足下列条件，对任务使用带默认发射策略的 `std::async` 就没问题：

- 该任务不必与调用 `get` 或 `wait` 的线程并发运行。
- 读写哪个线程的 `thread_local` 变量无关紧要。
- 要么能保证会对 `std::async` 返回的 future 调用 `get` 或 `wait`，要么可以接受该任务永不执行。
- 使用 `wait_for` 或 `wait_until` 的代码把推迟状态的可能性考虑在内。

如果其中任一条件不成立，你大概就想保证 `std::async` 会把任务调度为真正的异步执行。办法就是在调用时把 `std::launch::async` 作为第一个实参传进去：

```cpp
auto fut = std::async(std::launch::async, f);   // 以异步方式
                                                // 发射 f
```

事实上，有一个行为类似 `std::async`、但会自动把 `std::launch::async` 用作发射策略的函数，是件很方便的工具，而它写起来很容易，这很好。下面是 C++11 版本：

```cpp
template<typename F, typename... Ts>
inline
std::future<typename std::result_of<F(Ts...)>::type>
reallyAsync(F&& f, Ts&&... params)              // 返回在 params 上
{                                               // 异步调用 f 所得的
    return std::async(std::launch::async,       // future
                      std::forward<F>(f),
                      std::forward<Ts>(params)...);
}
```

这个函数接受一个可调用对象 `f` 和零个或多个形参 `params`，并把它们完美转发（见条款 25）给 `std::async`，同时把 `std::launch::async` 作为发射策略传入。与 `std::async` 一样，它返回一个 `std::future`，代表在 `params` 上调用 `f` 的结果。确定该结果的类型很容易，因为类型特征（type trait）`std::result_of` 会把它交给你。（关于类型特征的一般信息，见条款 9。）

`reallyAsync` 的用法与 `std::async` 完全一样：

```cpp
auto fut = reallyAsync(f);      // 异步运行 f；
                                // 若 std::async 会抛出，
                                // 则抛出
```

在 C++14 中，推导 `reallyAsync` 返回类型的能力使函数声明更加简洁：

```cpp
template<typename F, typename... Ts>
inline
auto                                            // C++14
reallyAsync(F&& f, Ts&&... params)
{
    return std::async(std::launch::async,
                      std::forward<F>(f),
                      std::forward<Ts>(params)...);
}
```

这个版本明确无误地表明：`reallyAsync` 除了以 `std::launch::async` 发射策略调用 `std::async` 之外，什么都不做。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `std::async` 的默认发射策略允许任务以异步或同步方式执行。
    - 这种灵活性在访问 `thread_local` 变量时带来不确定性，意味着任务可能永不执行，并且会影响基于超时的 `wait` 调用的程序逻辑。
    - 如果异步执行任务是必需的，就指定 `std::launch::async`。
