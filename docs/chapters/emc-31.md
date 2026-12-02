# 条款 31　避免使用默认捕获模式 {#emc-31}

<div class="chap-en">卷二《Effective Modern C++》 · 第 6 章 Lambda 表达式 · Item 31</div>
<div class="chap-meta"><span>约 2614 字</span><span>阅读约 6 分钟</span><span>18 个代码块</span></div>

!!! abstract "本条要点"
    C++11 有两种默认捕获模式：按引用与按值，两者都不该用。默认的按引用捕获一旦闭包活得比被捕获的局部变量或形参更久，闭包里的引用就会悬空；默认的按值捕获既挡不住指针被 `delete` 后留下的悬空指针（尤其是隐式捕获的 `this`），又会误导人以为闭包是自包含的。老老实实把 lambda 依赖的局部变量和形参一一列出，才是更稳妥的工程实践。

C++11 中有两种默认捕获模式（default capture mode）：按引用（by-reference）和按值（by-value）。默认的按引用捕获可能导致悬空引用（dangling reference）。默认的按值捕获则引诱你以为自己对这个问题免疫（其实并不），还哄得你以为闭包（closure）是自包含的（未必如此）。

以上就是本条款的「高管摘要」。如果你工程师的成分多于高管的成分，就会希望这些骨架上再添些血肉，那我们就从默认按引用捕获的危险说起。按引用捕获使闭包含有针对某个局部变量、或针对 lambda 定义处作用域内某个形参的引用。如果由该 lambda 创建的闭包的生存期（lifetime）超过那个局部变量或形参的生存期，闭包里的引用就会悬空。例如，假设我们有一个存放过滤函数的容器，每个过滤函数接受一个 `int`，返回一个 `bool`，表明传入的值是否满足该过滤条件：

```cpp
using FilterContainer =                     // 「using」的信息见条款 9，
    std::vector<std::function<bool(int)>>;  // 「std::function」的信息见条款 2
FilterContainer filters;                    // 过滤函数
```

我们可以像下面这样为 5 的倍数添加一个过滤器：

```cpp
filters.emplace_back(                        // 关于 emplace_back
    [](int value) { return value % 5 == 0; } // 的信息见条款 42
);
```

然而，我们可能需要把除数放到运行期计算，也就是说，不能简单地把 5 硬编码进 lambda。于是，添加过滤器的代码可能更像这样：

```cpp
void addDivisorFilter()
{
    auto calc1 = computeSomeValue1();
    auto calc2 = computeSomeValue2();
    auto divisor = computeDivisor(calc1, calc2);

    filters.emplace_back(                                // 危险！
        [&](int value) { return value % divisor == 0; }   // 引用了
    );                                                   // divisor，
}                                                        // 将会悬空！
```

这段代码是个等着发生的麻烦。lambda 引用了局部变量 `divisor`，而该变量在 `addDivisorFilter` 返回时就不复存在。那正好是 `filters.emplace_back` 返回之后的一瞬间，于是加进 `filters` 的这个函数基本上是一出生就死了。使用那个过滤器，几乎从它被创建的那一刻起就会导致未定义行为（undefined behavior）。

当然，如果对 `divisor` 的按引用捕获是显式写出的，同样的问题依然存在，

```cpp
filters.emplace_back(
    [&divisor](int value)               // 危险！对
    { return value % divisor == 0; }    // divisor 的引用
);                                      // 仍将悬空！
```

不过，捕获写成显式形式后，就更容易看出：这个 lambda 能否安全使用取决于 `divisor` 的生存期。而且，明确写出「divisor」这个名字，会提醒我们确保 `divisor` 活得至少和该 lambda 的闭包一样久。这比「`[&]`」所传达的那句泛泛的告诫——「确保别让任何东西悬空」——是具体得多的提醒。

如果你知道某个闭包会立即被使用（例如作为实参传给某个 STL 算法），而且不会被拷贝，那么它持有的引用就没有风险比创建其 lambda 的环境中的局部变量和形参活得更久。在这种情况下，你或许会争辩说，不存在悬空引用的风险，因此没有理由避免默认的按引用捕获模式。例如，我们的过滤 lambda 也许只是作为 C++11 中 `std::all_of` 的实参使用，而 `std::all_of` 返回一个区间内是否所有元素都满足某个条件：

```cpp
template<typename C>
void workWithContainer(const C& container)
{
    auto calc1 = computeSomeValue1();               // 同上
    auto calc2 = computeSomeValue2();               // 同上
    auto divisor = computeDivisor(calc1, calc2);    // 同上

    using ContElemT = typename C::value_type;       // 容器中元素的类型
    using std::begin;                               // 为了泛型性；
    using std::end;                                 // 见条款 13

    if (std::all_of(                                // 若容器中所有值
        begin(container), end(container),           // 都是 divisor 的
        [&](const ContElemT& value)                 // 倍数……
        { return value % divisor == 0; })
    ) {
        …                                           // 那是……
    } else {
        …                                           // 至少有一个不是……
    }
}
```

没错，这样做是安全的，但这种安全性多少有些岌岌可危。如果这个 lambda 被发现在其他场合也有用（例如作为要加入 `filters` 容器的函数），并被复制粘贴到某个其闭包可能比 `divisor` 活得还久的场合，你就又回到悬空之城了，而且捕获子句里没有任何东西会特意提醒你对 `divisor` 做生存期分析。

从长远看，把 lambda 所依赖的局部变量和形参显式列出，是更好的软件工程做法。

顺便说一句，C++14 允许在 lambda 的形参说明中使用 `auto`，这意味着上面那段代码在 C++14 中可以简化。`ContElemT` 这个 typedef 可以去掉，`if` 条件可以改写成下面这样：

```cpp
if (std::all_of(begin(container), end(container),
                [&](const auto& value)              // C++14
                { return value % divisor == 0; }))
```

解决 `divisor` 问题的一个办法是改用默认的按值捕获模式。也就是说，我们可以像下面这样把这个 lambda 加入 `filters`：

```cpp
filters.emplace_back(                                 // 现在
    [=](int value) { return value % divisor == 0; }   // divisor
);                                                    // 不会悬空
```

对这个例子来说这就够了，但一般而言，默认按值捕获并不是你想象中的那剂防止悬空的灵丹妙药。问题在于，如果你按值捕获一个指针，你会把该指针复制进由该 lambda 产生的闭包中，但你并不能阻止 lambda 之外的代码 `delete` 掉那个指针，从而让你的那些副本悬空。

「那种事绝不可能发生！」你抗议道。「读过第 4 章之后，我已是智能指针之家的信徒。只有卢瑟级的 C++98 程序员才会用裸指针和 `delete`。」这话也许不假，但与此无关，因为你实际上确实在用裸指针，而它们实际上确实可能在你脚下被 `delete` 掉。只不过在你现代 C++ 的编程风格里，源码中往往看不出这一点。

假设 `Widget` 能做的事情之一，就是向过滤器容器中添加条目：

```cpp
class Widget {
public:
    …                       // 构造函数等
    void addFilter() const; // 向 filters 中加入一个条目
private:
    int divisor;            // 用于 Widget 的过滤器
};
```

`Widget::addFilter` 可以这样定义：

```cpp
void Widget::addFilter() const
{
    filters.emplace_back(
        [=](int value) { return value % divisor == 0; }
    );
}
```

在那些浑然不觉的人看来，这像是安全的代码。这个 lambda 依赖 `divisor`，但默认的按值捕获模式保证 `divisor` 会被复制进由该 lambda 产生的任何闭包中，对吧？

错。完全错了。错得离谱。错得要命。

捕获只作用于 lambda 创建处作用域内可见的非 `static` 局部变量（包括形参）。在 `Widget::addFilter` 的函数体内，`divisor` 不是局部变量，它是 `Widget` 类的数据成员。它不能被捕获。而一旦去掉默认捕获模式，这段代码就通不过编译：

```cpp
void Widget::addFilter() const
{
    filters.emplace_back(                                // 错误！
        [](int value) { return value % divisor == 0; }    // divisor
    );                                                   // 不可用
}
```

此外，如果试图显式捕获 `divisor`（按值或按引用都无所谓），这种捕获也通不过编译，因为 `divisor` 不是局部变量，也不是形参：

```cpp
void Widget::addFilter() const
{
    filters.emplace_back(
        [divisor](int value)                    // 错误！没有可
        { return value % divisor == 0; }        // 捕获的局部 divisor
    );
}
```

于是，既然默认的按值捕获子句捕获的并不是 `divisor`，而少了默认的按值捕获子句代码又通不过编译，这到底是怎么回事？

解释的关键在于对一个裸指针的隐式使用：`this`。每个非 `static` 成员函数都有一个 `this` 指针，你每次提到类的数据成员时都在使用这个指针。例如，在任何 `Widget` 成员函数内部，编译器都会在内部把对 `divisor` 的使用替换成 `this->divisor`。在带默认按值捕获的那个 `Widget::addFilter` 版本中，

```cpp
void Widget::addFilter() const
{
    filters.emplace_back(
        [=](int value) { return value % divisor == 0; }
    );
}
```

被捕获的是 `Widget` 的 `this` 指针，而不是 `divisor`。编译器把这段代码当作下面这样来对待：

```cpp
void Widget::addFilter() const
{
    auto currentObjectPtr = this;
    filters.emplace_back(
        [currentObjectPtr](int value)
        { return value % currentObjectPtr->divisor == 0; }
    );
}
```

理解这一点，就等于理解：由这个 lambda 产生的闭包能否安全使用，取决于那个 `Widget` 的生存期——闭包中存着它的一份 `this` 指针副本。特别地，考虑下面这段代码，它依照第 4 章的做法，只使用智能的指针：

```cpp
using FilterContainer =                         // 同前
    std::vector<std::function<bool(int)>>;
FilterContainer filters;                        // 同前

void doSomeWork()
{
    auto pw =                                   // 创建 Widget；关于
        std::make_unique<Widget>();              // std::make_unique
                                                 // 的信息见条款 21
    pw->addFilter();                             // 加入使用
                                                 // Widget::divisor 的过滤器
    …
}                                                // 销毁 Widget；filters
                                                 // 现在持有悬空指针！
```

调用 `doSomeWork` 时，会创建一个依赖于 `std::make_unique` 所产生 `Widget` 对象的过滤器，也就是说，这个过滤器含有指向那个 `Widget` 的指针副本——即该 `Widget` 的 `this` 指针。这个过滤器被加入 `filters`，但当 `doSomeWork` 结束时，那个 `Widget` 被负责其生存期的 `std::unique_ptr` 销毁（见条款 18）。从那一刻起，`filters` 中就含有一个带有悬空指针的条目。

这个具体问题可以通过「先对你想要捕获的数据成员做一份局部副本，再捕获这份副本」来解决：

```cpp
void Widget::addFilter() const
{
    auto divisorCopy = divisor;                     // 复制数据成员

    filters.emplace_back(
        [divisorCopy](int value)                    // 捕获副本
        { return value % divisorCopy == 0; }        // 使用副本
    );
}
```

老实说，如果采用这种做法，默认按值捕获也能正常工作，

```cpp
void Widget::addFilter() const
{
    auto divisorCopy = divisor;                     // 复制数据成员

    filters.emplace_back(
        [=](int value)                              // 捕获副本
        { return value % divisorCopy == 0; }        // 使用副本
    );
}
```

但何必去招惹命运呢？正是默认捕获模式，才使得你原本以为在捕获 `divisor`，却意外捕获了 `this`。

在 C++14 中，捕获数据成员的更好办法是使用广义 lambda 捕获（generalized lambda capture，见条款 32）：

```cpp
void Widget::addFilter() const
{
    filters.emplace_back(                           // C++14：
        [divisor = divisor](int value)              // 把 divisor 复制进闭包
        { return value % divisor == 0; }            // 并使用副本
    );
}
```

不过，广义 lambda 捕获不存在默认捕获模式这回事，所以即便在 C++14 中，本条款的建议——避免使用默认捕获模式——依然成立。

默认按值捕获的另一个缺点是，它可能让人以为相应的闭包是自包含的，与闭包之外的数据变化相隔绝。一般而言这并不成立，因为 lambda 可能不仅依赖局部变量和形参（这些可以被捕获），还可能依赖具有静态存储期（static storage duration）的对象。这类对象定义在全局或命名空间作用域，或者在类、函数、文件内部声明为 `static`。这些对象可以在 lambda 内部使用，但它们不能被捕获。然而，写出一个默认按值捕获模式，却会给人它们被捕获了的印象。考虑我们前面见过的 `addDivisorFilter` 的修订版：

```cpp
void addDivisorFilter()
{
    static auto calc1 = computeSomeValue1();        // 现在为 static
    static auto calc2 = computeSomeValue2();        // 现在为 static
    static auto divisor =                           // 现在为 static
        computeDivisor(calc1, calc2);

    filters.emplace_back(
        [=](int value)                              // 什么都没捕获！
        { return value % divisor == 0; }            // 指的是上面的 static
    );

    ++divisor;                                      // 修改 divisor
}
```

随手翻看这段代码的人，看到「`[=]`」就想：「好，这个 lambda 把它用到的所有对象都复制了一份，因此是自包含的。」——这种误解是可以原谅的。但它并不是自包含的。这个 lambda 没有使用任何非 `static` 局部变量，所以什么都没捕获。倒是 lambda 的代码引用了 `static` 变量 `divisor`。当每次调用 `addDivisorFilter` 结束时 `divisor` 自增，任何经由这个函数加入 `filters` 的 lambda 都会表现出新的行为（对应 `divisor` 的新值）。实际上，这个 lambda 是按引用捕获了 `divisor`，这与默认按值捕获子句似乎暗示的东西直接矛盾。只要你远离默认按值捕获子句，就消除了代码以这种方式被误读的风险。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 默认的按引用捕获可能导致悬空引用。
    - 默认的按值捕获容易落入悬空指针的陷阱（尤其是 `this`），而且它会误导人以为 lambda 是自包含的。
