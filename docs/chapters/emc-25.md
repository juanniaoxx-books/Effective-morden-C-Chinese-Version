# 条款 25　对右值引用使用 std::move，对万能引用使用 std::forward {#emc-25}

<div class="chap-en">卷二《Effective Modern C++》 · 第 5 章 右值引用、移动语义与完美转发 · Item 25</div>
<div class="chap-meta"><span>约 3677 字</span><span>阅读约 9 分钟</span><span>19 个代码块</span></div>

!!! abstract "本条要点"
    右值引用一定绑定到可移动的对象，所以转发它时应无条件转换成右值（`std::move`）；万能引用只是有时绑定到右值，所以转发它时只能有条件地转换（`std::forward`）。对万能引用用 `std::move` 会把调用者的左值悄悄搬空；而给即将按值返回的局部变量套上 `std::move`，反而会挡掉返回值优化（RVO）。

右值引用只绑定到可移动的候选对象。如果你有一个右值引用形参，你就*知道*它所绑定的对象可能被移动：

```cpp
class Widget {
    Widget(Widget&& rhs);   // rhs 明确指向一个
    …                       // 可移动的对象
};
```

既然如此，你就会想以某种方式把这样的对象传给其他函数，使那些函数能够利用该对象的右值性。做法是把绑定到这类对象的形参转换成右值。正如条款 23 所解释的，这正是 `std::move` 所做的事，也正是它被创造出来的目的：

```cpp
class Widget {
public:
    Widget(Widget&& rhs)                    // rhs 是右值引用
    : name(std::move(rhs.name)),
      p(std::move(rhs.p))
    { … }
    …
private:
    std::string name;
    std::shared_ptr<SomeDataStructure> p;
};
```

另一方面，万能引用（见条款 24）*可能*绑定到可移动的对象。只有当万能引用是用右值初始化时，才应把它转换成右值。条款 23 解释说，这正是 `std::forward` 所做的事：

```cpp
class Widget {
public:
    template<typename T>
    void setName(T&& newName)               // newName 是
    { name = std::forward<T>(newName); }    // 万能引用
    …
};
```

简而言之，把右值引用转发给其他函数时，应当（经由 `std::move`）*无条件*转换成右值，因为它们*总是*绑定到右值；而转发万能引用时，应当（经由 `std::forward`）*有条件*地转换成右值，因为它们*只是有时*绑定到右值。

条款 23 解释说，对右值引用使用 `std::forward` 也能表现出正确的行为，但那样的源码啰唆、易错、不合惯用法，所以应当避免对右值引用使用 `std::forward`。更糟的是对万能引用使用 `std::move`，因为那会带来意外修改左值（例如局部变量）的后果：

```cpp
class Widget {
public:
    template<typename T>
    void setName(T&& newName)               // 万能引用
    { name = std::move(newName); }          // 能编译，但是
    …                                       // 坏、坏、坏！
private:
    std::string name;
    std::shared_ptr<SomeDataStructure> p;
};

std::string getWidgetName();                // 工厂函数

Widget w;

auto n = getWidgetName();                   // n 是局部变量

w.setName(n);                               // 把 n 移动进 w 了！

…                                           // n 的值现在未知
```

这里，局部变量 `n` 被传给了 `w.setName`，调用者完全可以被原谅地以为这是对 `n` 的只读操作。但由于 `setName` 内部用 `std::move` 无条件地把它的引用形参转换成右值，`n` 的值会被移动进 `w.name`，而 `n` 从 `setName` 调用返回时，其值将处于未指明状态。这种行为足以让调用者陷入绝望——甚至诉诸暴力。

你可能会辩解说，`setName` 本不该把它的形参声明为万能引用。万能引用不能是 `const`（见条款 24），而 `setName` 显然不该修改它的形参。你可能会指出，如果 `setName` 干脆针对 `const` 左值和右值分别重载，整个问题本来就可以避免。像这样：

```cpp
class Widget {
public:
    void setName(const std::string& newName)    // 从
    { name = newName; }                         // const 左值设置

    void setName(std::string&& newName)         // 从
    { name = std::move(newName); }              // 右值设置
    …
};
```

在本例中，这当然行得通，但它有缺点。首先，要写和维护的源码更多（两个函数而不是一个模板）。其次，它可能效率更低。例如，考虑 `setName` 的这次使用：

```cpp
w.setName("Adela Novak");
```

若用接受万能引用的那个版本的 `setName`，字符串字面量 `"Adela Novak"` 会被传给 `setName`，再由它转给 `w` 内部那个 `std::string` 的赋值运算符。于是 `w` 的 `name` 数据成员就直接由该字符串字面量赋值；不会产生任何临时的 `std::string` 对象。然而，若用重载版本的 `setName`，就会创建一个临时 `std::string` 对象供 `setName` 的形参绑定，然后这个临时 `std::string` 再被移动进 `w` 的数据成员。因此，一次 `setName` 调用将执行一次 `std::string` 构造函数（用于创建临时对象）、一次 `std::string` 移动赋值运算符（把 `newName` 移入 `w.name`）和一次 `std::string` 析构函数（销毁临时对象）。这几乎肯定比只调用接受 `const char*` 指针的 `std::string` 赋值运算符要昂贵。额外的开销很可能因实现而异，而这份开销是否值得操心，又因应用和库而异；但事实是，用一个在左值引用和右值引用上重载的函数对来替代接受万能引用的模板，在某些情况下很可能带来运行期开销。如果我们把例子推广一下，让 `Widget` 的数据成员可以是任意类型（而不是已知的 `std::string`），性能差距可能显著拉大，因为并非所有类型的移动都像 `std::string` 那样廉价（见条款 29）。

然而，在左值和右值上重载最严重的问题，既不是源码的篇幅，也不是它是否合乎惯用法，更不是代码的运行期性能。问题在于这种设计的可扩展性很差。`Widget::setName` 只接受一个形参，所以只需要两个重载；但对于接受多个形参、且每个形参都可能是左值或右值的函数，重载数量会呈几何级数增长：`n` 个形参就需要 2<sup>n</sup> 个重载。这还不是最糟的。有些函数——其实是函数模板——接受*不限数量*的形参，其中每个都可能是左值或右值。这类函数的典型代表是 `std::make_shared`，以及 C++14 起的 `std::make_unique`（见条款 21）。看看它们最常用重载的声明：

```cpp
template<class T, class... Args>                // 来自 C++11
shared_ptr<T> make_shared(Args&&... args);      // 标准库

template<class T, class... Args>                // 来自 C++14
unique_ptr<T> make_unique(Args&&... args);      // 标准库
```

对于这类函数，在左值和右值上重载根本不是一个选项：万能引用是唯一的出路。而我可以向你保证，在这类函数内部，当把万能引用形参传给其他函数时，`std::forward` 会被施加上去。这正是你应该做的。

嗯，通常是。最终是。但未必一开始就是。在某些情况下，你会想在单个函数中多次使用绑定到某个右值引用或万能引用的对象，并且要确保在你用完它之前，它不会被移动走。这种情况下，你会希望只对该引用的*最后*一次使用施加 `std::move`（对右值引用）或 `std::forward`（对万能引用）。例如：

```cpp
template<typename T>                        // text 是
void setSignText(T&& text)                  // 万能引用
{
    sign.setText(text);                     // 使用 text，
                                            // 但不修改它

    auto now =                              // 获取当前时间
        std::chrono::system_clock::now();

    signHistory.add(now,
                    std::forward<T>(text)); // 有条件地把 text
}                                           // 转换成右值
```

这里，我们要确保 `text` 的值不会被 `sign.setText` 改动，因为我们在调用 `signHistory.add` 时还要用到那个值。因此才只对万能引用的最后一次使用施加 `std::forward`。

对 `std::move` 而言，同样的思路也适用（即，在右值引用最后一次被使用时对它施加 `std::move`），但要注意：在少数情况下，你会想调用 `std::move_if_noexcept` 而不是 `std::move`。何时需要、为何需要，请查阅条款 14。

如果你所在的函数是按值返回的，而你要返回一个绑定到右值引用或万能引用的对象，那么在返回该引用时，你会想施加 `std::move` 或 `std::forward`。想弄清原因，请考虑一个把两个矩阵相加的 `operator+` 函数，其中左侧矩阵已知是右值（因此它的存储可以被复用来存放矩阵之和）：

```cpp
Matrix                                  // 按值返回
operator+(Matrix&& lhs, const Matrix& rhs)
{
    lhs += rhs;
    return std::move(lhs);              // 把 lhs 移动进
}                                       // 返回值
```

通过在 `return` 语句中（经由 `std::move`）把 `lhs` 转换成右值，`lhs` 将被移动进函数的返回值位置。如果把这次 `std::move` 调用省掉，

```cpp
Matrix                                  // 同上
operator+(Matrix&& lhs, const Matrix& rhs)
{
    lhs += rhs;
    return lhs;                         // 把 lhs 拷贝进
}                                       // 返回值
```

`lhs` 是左值这一事实就会迫使编译器改为把它**拷贝**进返回值位置。假设 `Matrix` 类型支持移动构造，而移动构造比拷贝构造更高效，那么在 `return` 语句中使用 `std::move` 会产生更高效的代码。

如果 `Matrix` 不支持移动，那么把它转换成右值也无害，因为这个右值只会被 `Matrix` 的拷贝构造函数拷贝（见条款 23）。如果 `Matrix` 日后经过修改而支持了移动，`operator+` 会在下一次编译时自动受益。既然如此，对从按值返回的函数中返回的右值引用施加 `std::move`，不会有任何损失（而且可能获益良多）。

万能引用与 `std::forward` 的情形类似。考虑一个函数模板 `reduceAndCopy`，它接受一个可能尚未约简的 `Fraction` 对象，对其约简，然后返回约简后值的副本。如果原对象是右值，它的值应当被移动进返回值（从而省去制作副本的开销）；但如果原对象是左值，就必须真正创建一个副本。因此：

```cpp
template<typename T>
Fraction                                // 按值返回
reduceAndCopy(T&& frac)                 // 万能引用形参
{
    frac.reduce();
    return std::forward<T>(frac);       // 右值移入返回值，
}                                       // 左值则拷贝
```

如果把这次 `std::forward` 调用省掉，`frac` 就会被无条件地拷贝进 `reduceAndCopy` 的返回值。

有些程序员拿到上面这些信息后，试图把它外推到并不适用的场合。「既然对正要被拷贝进返回值的右值引用形参使用 `std::move`，能把拷贝构造变成移动构造，」他们推理道，「那我也可以对正要返回的局部变量施加同样的优化。」换句话说，他们认为，给定一个按值返回局部变量的函数，比如这个，

```cpp
Widget makeWidget()             // makeWidget 的「拷贝」版
{
    Widget w;                   // 局部变量
    …                           // 配置 w
    return w;                   // 把 w「拷贝」进返回值
}
```

他们可以「优化」它，把「拷贝」变成移动：

```cpp
Widget makeWidget()             // makeWidget 的「移动」版
{
    Widget w;
    …
    return std::move(w);        // 把 w 移动进返回值
}                               // （不要这样做！）
```

我如此大量地使用引号，应当能提示你：这条推理是有缺陷的。但它为什么有缺陷？

它有缺陷，是因为在这种优化上，标准化委员会远远走在这类程序员前面。人们早就认识到，`makeWidget` 的「拷贝」版可以通过在分配给函数返回值的内存中构造局部变量 `w`，来避免拷贝它。这被称为返回值优化（return value optimization，RVO），而且自 C++ 标准诞生之日起，它就得到了标准的明确许可。

把这种许可写成条文是件讲究的事，因为你只希望在不影响软件可观察行为的地方才允许这种拷贝消除（copy elision）。用转述标准中那套法律腔（可以说是有害的）文字的话来说，这项许可规定：对于按值返回的函数，如果 (1) 局部对象的类型与函数返回的类型相同，且 (2) 被返回的正是该局部对象，编译器就可以消除对该局部对象的拷贝（或移动）。[^2] 明白了这一点，再来看 `makeWidget` 的「拷贝」版：

```cpp
Widget makeWidget()             // makeWidget 的「拷贝」版
{
    Widget w;
    …
    return w;                   // 把 w「拷贝」进返回值
}
```

两个条件在这里都满足，而且我可以向你保证，对于这段代码，每个像样的 C++ 编译器都会运用 RVO 来避免拷贝 `w`。这意味着 `makeWidget` 的「拷贝」版实际上什么都没拷贝。

`makeWidget` 的「移动」版所做的正如其名（假设 `Widget` 提供了移动构造函数）：它把 `w` 的内容移动进 `makeWidget` 的返回值位置。但编译器为什么不用 RVO 来消除这次移动，依然在分配给函数返回值的内存中构造 `w` 呢？答案很简单：它们不能。条件 (2) 规定，只有当被返回的是局部对象时才可以实施 RVO，而 `makeWidget` 的「移动」版所做的并非如此。再看看它的 `return` 语句：

```cpp
return std::move(w);
```

这里被返回的不是局部对象 `w`，而是*指向* `w` 的引用——`std::move(w)` 的结果。返回指向局部对象的引用不满足 RVO 所需的条件，所以编译器必须把 `w` 移动进函数的返回值位置。那些想通过给正要返回的局部变量施加 `std::move` 来帮编译器优化的开发者，实际上是在限制编译器可用的优化选项！

但 RVO 是一种优化。即便标准允许编译器消除拷贝和移动操作，也并未*要求*它们这样做。也许你生性多疑，担心编译器会仅仅因为「做得到」就用拷贝操作来惩罚你。又也许你足够有洞察力，能看出存在一些 RVO 难以实现的情形，例如函数中不同的控制路径返回不同的局部变量。（编译器得生成代码，在分配给函数返回值的内存中构造相应的局部变量，可编译器怎么能确定哪个局部变量才是相应的那个？）如果是这样，你可能愿意付出一次移动的代价，作为防止拷贝开销的保险。也就是说，你可能仍然认为，对正要返回的局部对象施加 `std::move` 是合理的，因为这样你就能安心：自己永远不会为一次拷贝买单。

即便如此，对局部对象施加 `std::move` *仍然*是个坏主意。标准中许可 RVO 的那部分接着规定：如果满足 RVO 的条件，但编译器选择不执行拷贝消除，那么被返回的对象必须被当作右值处理。实际上，标准要求：当 RVO 被许可时，要么发生拷贝消除，要么对正在返回的局部对象隐式施加 `std::move`。所以在 `makeWidget` 的「拷贝」版中，

```cpp
Widget makeWidget()             // 同前
{
    Widget w;
    …
    return w;
}
```

编译器要么消除对 `w` 的拷贝，要么必须把该函数视为是这样写的：

```cpp
Widget makeWidget()
{
    Widget w;
    …
    return std::move(w);        // 把 w 当作右值，因为
}                               // 没有执行拷贝消除
```

对按值的函数形参来说，情形类似。就函数的返回值而言，它们没有资格享受拷贝消除，但如果它们被返回，编译器必须把它们当作右值。因此，如果你的源码写的是

```cpp
Widget makeWidget(Widget w)     // 按值形参，其类型
{                               // 与函数返回类型相同
    …
    return w;
}
```

编译器必须把它视为是这样写的：

```cpp
Widget makeWidget(Widget w)
{
    …
    return std::move(w);        // 把 w 当作右值
}
```

这意味着，如果你对一个从按值返回的函数中返回的局部对象使用 `std::move`，你帮不了编译器（如果它们不执行拷贝消除，本来就必须把该局部对象当作右值），但你确实能妨碍它们（因为排除了 RVO）。有些场合下，对局部变量施加 `std::move` 是合理的（即，当你要把它传给某个函数，并且知道自己不会再使用这个变量时），但作为 `return` 语句的一部分——尤其当它本来有资格享受 RVO，或者返回的是一个按值形参时——并不属于此类。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 在右值引用和万能引用各自最后一次被使用时，对右值引用施加 `std::move`，对万能引用施加 `std::forward`。
    - 对于从按值返回的函数中返回的右值引用和万能引用，也做同样的事。
    - 如果局部对象本来有资格享受返回值优化，就绝不要对它施加 `std::move` 或 `std::forward`。

[^2]: 有资格的局部对象包括大多数局部变量（例如 `makeWidget` 内的 `w`）以及作为 `return` 语句的一部分创建的临时对象。函数形参不合格。有些人把 RVO 在具名局部对象与不具名（即临时）局部对象上的应用加以区分，把 RVO 这个术语限定用于不具名对象，而把在具名对象上的应用称为具名返回值优化（named return value optimization，NRVO）。
