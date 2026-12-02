# 条款 37　使 std::thread 在所有路径上不可 join {#emc-37}

<div class="chap-en">卷二《Effective Modern C++》 · 第 7 章 并发 API · Item 37</div>
<div class="chap-meta"><span>约 2944 字</span><span>阅读约 7 分钟</span><span>6 个代码块</span></div>

!!! abstract "本条要点"
    每个 `std::thread` 对象要么可 join（joinable），要么不可 join（unjoinable）；销毁一个可 join 的 `std::thread` 会直接终止程序，所以必须保证从作用域的每一条出口路径离开时它都已经不可 join。标准库没有为 `std::thread` 提供这样的 RAII 类，但自己写一个 `ThreadRAII` 并不难，只需让调用者指定析构时执行 `join` 还是 `detach`。相对而言，析构时 `join` 可能带来难以调试的性能异常，析构时 `detach` 可能带来难以调试的未定义行为；此外，应把 `std::thread` 数据成员声明在数据成员列表的最后。

每个 `std::thread` 对象处于两种状态之一：可 join（joinable）或不可 join（unjoinable）。可 join 的 `std::thread` 对应一个底层的异步执行线程，那个线程正在运行，或者可能运行。例如，一个 `std::thread` 所对应的底层线程即使处于阻塞状态或正在等待被调度，它仍然是可 join 的。所对应的底层线程已经运行完毕的 `std::thread` 对象同样被视为可 join 的。

不可 join 的 `std::thread` 就是你所想的那样：一个不可 join 的 `std::thread`。不可 join 的 `std::thread` 对象包括：

- 默认构造的 `std::thread`。这样的 `std::thread` 没有要执行的函数，因此不对应任何底层执行线程。

- 被移出（move from）的 `std::thread` 对象。移动的结果是：该 `std::thread` 原先对应的底层执行线程（如果有的话）现在对应另一个 `std::thread`。

- 已被 `join` 的 `std::thread`。`join` 之后，该 `std::thread` 对象不再对应那个已经结束运行的底层执行线程。

- 已被 `detach` 的 `std::thread`。`detach` 切断了 `std::thread` 对象与它所对应的底层执行线程之间的联系。

`std::thread` 是否可 join 之所以重要，一个原因在于：如果对一个可 join 的线程调用析构函数，程序就会被终止。例如，假设有一个函数 `doWork`，它接受一个过滤函数 `filter` 和一个最大值 `maxVal` 作为形参。`doWork` 先检查确保其计算所需的所有条件都已满足，然后用 0 到 `maxVal` 之间所有通过过滤的值执行计算。如果做过滤很耗时，判断 `doWork` 的条件是否满足也很耗时，那么把这两件事并发地做就是合理的。

我们更愿意为此采用基于任务（task-based）的设计（见条款 35），但先假设我们想设置做过滤的那个线程的优先级。条款 35 说明，这需要用到该线程的原生句柄（native handle），而它只能通过 `std::thread` 的 API 访问；基于任务的 API（即 future）并不提供它。因此我们的做法将基于线程，而不是基于任务。

我们可能写出这样的代码：

```cpp
constexpr auto tenMillion = 10000000;          // 关于 constexpr
                                               // 见条款 15

bool doWork(std::function<bool(int)> filter,   // 返回计算是否
            int maxVal = tenMillion)           // 已执行；
{                                              // 关于 std::function
                                               // 见条款 2
    std::vector<int> goodVals;                 // 满足 filter
                                               // 的值
    std::thread t([&filter, maxVal, &goodVals] // 填充
                  {                            // goodVals
                      for (auto i = 0; i <= maxVal; ++i)
                      { if (filter(i)) goodVals.push_back(i); }
                  });

    auto nh = t.native_handle();               // 用 t 的原生
    …                                          // 句柄设置
                                               // t 的优先级

    if (conditionsAreSatisfied()) {
        t.join();                              // 让 t 完成
        performComputation(goodVals);
        return true;                           // 计算已
    }                                          // 执行
    return false;                              // 计算未
}                                              // 执行
```

在我解释这段代码为什么有问题之前，先说明一点：在 C++14 中，利用 C++14 允许用单引号作数位分隔符的能力，可以把 `tenMillion` 的初始值写得更易读：

```cpp
constexpr auto tenMillion = 10'000'000;        // C++14
```

我还想说明一点：在 `t` 已经开始运行之后再设置它的优先级，有点像那句老话说的「马已跑掉才关马厩门」。更好的设计是让 `t` 以挂起状态（suspended）启动（这样就可以在它做任何计算之前调整其优先级），但我不想用那段代码分散你的注意力。如果你反而因为这里没给出代码而更分心，那就去看条款 39，它演示了如何让线程以挂起状态启动。

不过还是回到 `doWork`。如果 `conditionsAreSatisfied()` 返回 `true`，一切正常；但如果它返回 `false` 或者抛出异常，那么在 `doWork` 结尾调用 `std::thread` 对象 `t` 的析构函数时，`t` 将是可 join 的。这就会导致程序被终止。

你可能会问，`std::thread` 的析构函数为什么要这样表现。这是因为另外两种显而易见的做法可以说更糟。它们是：

- 隐式 `join`。在这种情况下，`std::thread` 的析构函数会等待其底层异步执行线程完成。这听起来合理，但它可能导致难以追查的性能异常。例如，如果 `conditionsAreSatisfied()` 已经返回了 `false`，`doWork` 却还要等待过滤函数作用于所有值，这会让人觉得违反直觉。

- 隐式 `detach`。在这种情况下，`std::thread` 的析构函数会切断 `std::thread` 对象与其底层执行线程之间的联系。底层线程会继续运行。这听起来并不比 `join` 的做法更不合理，但它可能导致更糟的调试问题。例如在 `doWork` 中，`goodVals` 是一个按引用捕获的局部变量。它还会在 lambda 内部被修改（通过调用 `push_back`）。那么假设，在那个 lambda 异步运行期间，`conditionsAreSatisfied()` 返回了 `false`。这种情况下，`doWork` 将返回，它的局部变量（包括 `goodVals`）将被销毁。它的栈帧将被弹出，其线程的执行将在 `doWork` 的调用点继续。

调用点之后的语句在某个时刻会再发起函数调用，其中至少有一个这样的调用很可能会用到曾经属于 `doWork` 栈帧的部分或全部内存。我们把这样的函数称为 `f`。在 `f` 运行期间，`doWork` 启动的那个 lambda 仍在异步运行。那个 lambda 可能对「原本是 `goodVals`、现在位于 `f` 栈帧某处」的那段栈内存调用 `push_back`。这样的调用会修改原本属于 `goodVals` 的内存，这意味着，从 `f` 的角度看，它自己栈帧中的内存内容可能会自发地改变！想象一下调试起来会有多「有趣」。

标准化委员会（Standardization Committee）认为，销毁可 join 线程的后果足够严重，所以他们基本上禁掉了这种做法（具体做法是指定销毁可 join 线程会导致程序终止）。

这就把责任压到了你身上：如果你使用一个 `std::thread` 对象，就要确保在离开它所在作用域的每一条路径上都把它变成不可 join 的。但覆盖每一条路径可能很复杂。这既包括自然执行到作用域末尾，也包括通过 `return`、`continue`、`break`、`goto` 或异常跳出。路径可能很多。

每当你想在一个代码块的每一条出口路径上执行某个动作时，通常的做法是把该动作放进某个局部对象的析构函数里。这样的对象称为 RAII 对象（RAII object），它们所属的类称为 RAII 类（RAII class）。（RAII 本身代表「资源获取即初始化」（Resource Acquisition Is Initialization），尽管这项技术的关键是销毁，而不是初始化。）RAII 类在标准库中很常见。例子包括 STL 容器（每个容器的析构函数都会销毁容器的内容并释放其内存）、标准智能指针（条款 18–20 说明 `std::unique_ptr` 的析构函数会对它所指向的对象调用其删除器，而 `std::shared_ptr` 和 `std::weak_ptr` 的析构函数会递减引用计数）、`std::fstream` 对象（它们的析构函数会关闭对应的文件），等等。然而，标准库中并没有针对 `std::thread` 对象的标准 RAII 类，也许是因为标准化委员会既然已经把 `join` 和 `detach` 都当作默认选项否定了，就干脆不知道该让这样的类做什么。幸运的是，自己写一个并不难。例如，下面的类允许调用者指定在 `ThreadRAII` 对象（针对 `std::thread` 的 RAII 对象）被销毁时，应当调用 `join` 还是 `detach`：

```cpp
class ThreadRAII {
public:
    enum class DtorAction { join, detach };        // 关于 enum class
                                                   // 见条款 10
    ThreadRAII(std::thread&& t, DtorAction a)      // 在析构函数中
    : action(a), t(std::move(t)) {}                // 对 t 执行动作 a

    ~ThreadRAII()
    {                                              // 关于可 join 性
        if (t.joinable()) {                        // 的检查见下文
            if (action == DtorAction::join) {
                t.join();
            } else {
                t.detach();
            }
        }
    }

    std::thread& get() { return t; }               // 见下文

private:
    DtorAction action;
    std::thread t;
};
```

我希望这段代码大体上是自解释的，但下面几点可能有所帮助：

- 构造函数只接受 `std::thread` 右值，因为我们想把传入的 `std::thread` 移动进 `ThreadRAII` 对象。（回忆一下，`std::thread` 对象是不可复制的。）

- 构造函数中形参的顺序是为了对调用者直观（先指定 `std::thread`、再指定析构动作，比反过来更合理），但成员初始化列表则与数据成员的声明顺序保持一致。这个顺序把 `std::thread` 对象放在最后。在这个类里，顺序无关紧要，但一般而言，一个数据成员的初始化可能依赖于另一个数据成员，而且 `std::thread` 对象可能在初始化之后立即开始运行某个函数，所以养成把它们声明在类中最后的习惯是好的。这保证了它们被构造时，位于它们之前的所有数据成员都已经初始化完成，因此可以被与 `std::thread` 数据成员对应的、异步运行的线程安全访问。

- `ThreadRAII` 提供 `get` 函数，用以访问底层的 `std::thread` 对象。这类似于标准智能指针类提供的 `get` 函数，后者用于访问其底层裸指针。提供 `get` 使 `ThreadRAII` 无需复制 `std::thread` 的完整接口，这也意味着 `ThreadRAII` 对象可以用在需要 `std::thread` 对象的场合。

- 在 `ThreadRAII` 的析构函数对 `std::thread` 对象 `t` 调用成员函数之前，它会先检查 `t` 是否可 join。这是必要的，因为对一个不可 join 的线程调用 `join` 或 `detach` 会产生未定义行为。有可能客户代码先构造了一个 `std::thread`，用它创建了 `ThreadRAII` 对象，又用 `get` 取得对 `t` 的访问权，然后对 `t` 做了移动，或者对 `t` 调用了 `join` 或 `detach`。这些操作中的每一个都会使 `t` 变成不可 join 的。

如果你担心下面这段代码中存在竞态：

```cpp
if (t.joinable()) {
    if (action == DtorAction::join) {
        t.join();
    } else {
        t.detach();
    }
}
```

因为在对 `t.joinable()` 求值之后、调用 `join` 或 `detach` 之前，另一个线程可能把 `t` 变成不可 join 的，那么你的直觉值得称赞，但你的担心是没有根据的。`std::thread` 对象只能通过成员函数调用把状态从可 join 改为不可 join，例如 `join`、`detach` 或移动操作。在 `ThreadRAII` 对象的析构函数被调用时，不应该有别的线程正在对该对象调用成员函数。如果真有同时发生的调用，那无疑是竞态，但它不在析构函数内部，而在客户代码里——是客户代码试图同时对一个对象调用两个成员函数（析构函数和别的什么）。一般而言，对同一个对象同时调用成员函数，只有在全部都是 `const` 成员函数时才是安全的（见条款 16）。

在我们的 `doWork` 例子中运用 `ThreadRAII`，看起来会是这样：

```cpp
bool doWork(std::function<bool(int)> filter,      // 同前
            int maxVal = tenMillion)
{
    std::vector<int> goodVals;                    // 同前

    ThreadRAII t(                                 // 使用 RAII 对象
        std::thread([&filter, maxVal, &goodVals]
                    {
                        for (auto i = 0; i <= maxVal; ++i)
                        { if (filter(i)) goodVals.push_back(i); }
                    }),
        ThreadRAII::DtorAction::join              // RAII 动作
    );

    auto nh = t.get().native_handle();
    …

    if (conditionsAreSatisfied()) {
        t.get().join();
        performComputation(goodVals);
        return true;
    }

    return false;
}
```

在这个例子中，我们选择在 `ThreadRAII` 的析构函数里对异步运行的线程执行 `join`，因为正如前面看到的，执行 `detach` 可能会导致真正噩梦般的调试。前面也看到，执行 `join` 可能导致性能异常（说实话，那也可能不易调试），但在未定义行为（`detach` 会带来的后果）、程序终止（直接使用 `std::thread` 的后果）和性能异常之间做选择，性能异常似乎是一堆坏选项里最好的一个。

遗憾的是，条款 39 会说明，用 `ThreadRAII` 在 `std::thread` 析构时执行 `join`，有时不仅会导致性能异常，还会导致程序挂起。这类问题的「正确」解法是通知那个异步运行的 lambda：我们不再需要它的工作，它应当提前返回；但 C++11 并不支持可中断线程（interruptible thread）。这类线程可以手工实现，但那是本书范围之外的话题。

> 脚注 3：Anthony Williams 的 *C++ Concurrency in Action*（Manning Publications, 2012）第 9.2 节对此有很好的论述。

条款 17 说明，由于 `ThreadRAII` 声明了析构函数，编译器就不会生成移动操作，但没有理由让 `ThreadRAII` 对象不可移动。如果编译器生成这些函数，它们会做正确的事，所以显式请求创建它们是恰当的：

```cpp
class ThreadRAII {
public:
    enum class DtorAction { join, detach };        // 同前
    ThreadRAII(std::thread&& t, DtorAction a)      // 同前
    : action(a), t(std::move(t)) {}

    ~ThreadRAII()
    {
        …                                          // 同前
    }

    ThreadRAII(ThreadRAII&&) = default;            // 支持
    ThreadRAII& operator=(ThreadRAII&&) = default; // 移动

    std::thread& get() { return t; }               // 同前

private:                                           // 同前
    DtorAction action;
    std::thread t;
};
```

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 让 `std::thread` 在所有路径上都不可 join。
    - 析构时 `join` 可能导致难以调试的性能异常。
    - 析构时 `detach` 可能导致难以调试的未定义行为。
    - 在数据成员列表中把 `std::thread` 对象声明在最后。
