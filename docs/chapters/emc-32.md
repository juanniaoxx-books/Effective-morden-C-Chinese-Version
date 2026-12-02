# 条款 32　使用初始化捕获将对象移入闭包 {#emc-32}

<div class="chap-en">卷二《Effective Modern C++》 · 第 6 章 Lambda 表达式 · Item 32</div>
<div class="chap-meta"><span>约 2523 字</span><span>阅读约 6 分钟</span><span>8 个代码块</span></div>

!!! abstract "本条要点"
    按值捕获与按引用捕获都无法满足两种需求：把只可移动（move-only）的对象弄进闭包，以及把拷贝昂贵而移动廉价的对象高效地弄进闭包。C++14 的初始化捕获（init capture）直接支持这件事：在捕获列表里为新数据成员起名，再用任意表达式初始化它。用 C++11 编译器时，可以靠手写类或 `std::bind` 模拟出同样的效果。

有时按值捕获和按引用捕获都不是你想要的。如果你有一个只可移动（move-only）的对象（例如 `std::unique_ptr` 或 `std::future`）想弄进闭包，C++11 没有提供任何办法。如果你有一个拷贝代价高昂而移动代价低廉的对象（例如标准库中的大多数容器），并且想把它弄进闭包，你会宁愿移动它而不是拷贝它。然而同样地，C++11 还是没有提供任何办法来做到这一点。

但那是 C++11 的情况。C++14 就不同了。它直接支持把对象移入闭包。如果你的编译器符合 C++14，那就欢欣鼓舞地读下去吧。如果你还在用 C++11 编译器，你也应当欢欣鼓舞地读下去，因为在 C++11 中有办法近似地实现移动捕获（move capture）。

甚至在 C++11 被通过的时候，缺少移动捕获就已经被认识到是一处不足。最直截了当的补救办法本应是在 C++14 中把它加进去，但标准委员会选择了另一条路。他们引入了一种新的捕获机制，它灵活到「按移动捕获」只不过是它能表演的众多把戏之一。这项新能力称为初始化捕获（init capture）。C++11 的各种捕获形式能做的事，它几乎都能做，而且还能做更多。用初始化捕获唯一无法表达的东西是默认捕获模式，但条款 31 已经说明，你反正应当远离那些东西。（对于 C++11 捕获所能覆盖的情形，初始化捕获的语法略显啰唆，所以在 C++11 捕获就足以完成任务的情况下，用它完全合情合理。）

使用初始化捕获，你可以指定

1. 由该 lambda 生成的闭包类中某个数据成员的名字，以及
2. 初始化该数据成员的表达式。

下面是使用初始化捕获把一个 `std::unique_ptr` 移入闭包的方法：

```cpp
class Widget {                          // 某种有用的类型
public:
    …
    bool isValidated() const;
    bool isProcessed() const;
    bool isArchived() const;
private:
    …
};

auto pw = std::make_unique<Widget>();   // 创建 Widget；关于
                                        // std::make_unique 的信息
                                        // 见条款 21
…                                       // 配置 *pw

auto func = [pw = std::move(pw)]        // 用 std::move(pw)
            { return pw->isValidated()  // 初始化闭包中的
              && pw->isArchived(); };   // 数据成员
```

高亮显示的那段文本构成了初始化捕获。在「`=`」左边，是你正在指定的闭包类中数据成员的名字；在右边，是初始化表达式。有趣的是，「`=`」左边的作用域与右边的作用域并不相同。左边的作用域是闭包类的作用域，右边的作用域则与定义该 lambda 的地方相同。在上面的例子中，「`=`」左边的名字 `pw` 指的是闭包类中的一个数据成员，而右边的名字 `pw` 指的是在 lambda 之上声明的那个对象，也就是由 `std::make_unique` 调用初始化的那个变量。因此「`pw =` `std::move(pw)`」的意思是：「在闭包中创建一个数据成员 `pw`，并用对局部变量 `pw` 施加 `std::move` 的结果来初始化该数据成员。」

和通常一样，lambda 体内的代码处于闭包类的作用域中，所以那里对 `pw` 的使用指的都是闭包类的数据成员。

这个例子中「配置 `*pw`」这条注释表明：在 `Widget` 由 `std::make_unique` 创建出来之后、在指向该 `Widget` 的 `std::unique_ptr` 被该 lambda 捕获之前，这个 `Widget` 会被以某种方式修改。如果不需要这样的配置，也就是说，如果 `std::make_unique` 创建出来的 `Widget` 已处于适合被该 lambda 捕获的状态，那么局部变量 `pw` 就是多余的，因为闭包类的数据成员可以直接由 `std::make_unique` 初始化：

```cpp
auto func = [pw = std::make_unique<Widget>()]   // 用对 make_unique
            { return pw->isValidated()          // 的调用结果初始化
              && pw->isArchived(); };           // 闭包中的数据成员
```

这应当清楚地表明，C++14 中「捕获」的概念相对 C++11 有了相当大的推广，因为在 C++11 中，捕获一个表达式的结果是不可能的。因此，初始化捕获的另一个名字是广义 lambda 捕获（generalized lambda capture）。

但如果你所用的编译器有一个或多个不支持 C++14 的初始化捕获，那该怎么办？在一种缺乏移动捕获支持的语言里，你怎样才能完成移动捕获？记住，lambda 表达式只不过是一种让编译器生成某个类并创建该类型对象的途径。你用 lambda 能做到的事，没有一件不能手工做到。例如，我们刚刚看到的 C++14 示例代码，用 C++11 可以这样写：

```cpp
class IsValAndArch {                            // 「已验证且已归档」
public:
    using DataType = std::unique_ptr<Widget>;

    explicit IsValAndArch(DataType&& ptr)       // 条款 25 解释了
    : pw(std::move(ptr)) {}                     // std::move 的用法

    bool operator()() const
    { return pw->isValidated() && pw->isArchived(); }

private:
    DataType pw;
};

auto func = IsValAndArch(std::make_unique<Widget>());
```

这比写 lambda 要费事，但它改变不了这样一个事实：如果你想要一个能对其数据成员做移动初始化的 C++11 类，那么在你和你的愿望之间，只隔着花点时间敲键盘而已。

如果你想继续用 lambda（考虑到它们的便利，你多半想），那么在 C++11 中可以通过下面两步来模拟移动捕获：

1. 把要捕获的对象移入由 `std::bind` 产生的函数对象，以及
2. 给该 lambda 一个对「被捕获」对象的引用。

如果你熟悉 `std::bind`，这段代码就相当直白。如果你不熟悉 `std::bind`，这段代码需要花点时间适应，但它值得费这个劲。

假设你想创建一个局部的 `std::vector`，往里面放一组合适的值，然后把它移入一个闭包。在 C++14 中，这很容易：

```cpp
std::vector<double> data;                       // 要移入闭包的对象

…                                               // 填充 data

auto func = [data = std::move(data)]            // C++14 的初始化捕获
            { /* 对 data 的使用 */ };
```

我把这段代码的关键部分高亮出来了：你想移动的对象的类型（`std::vector<double>`）、该对象的名字（`data`），以及初始化捕获的初始化表达式（`std::move(data)`）。C++11 中的等价写法如下，其中我也高亮了同样的关键部分：

```cpp
std::vector<double> data;                       // 同上

…                                               // 同上

auto func =
    std::bind(                                  // C++11 对初始化
        [](const std::vector<double>& data)     // 捕获的模拟
        { /* 对 data 的使用 */ },
        std::move(data)
    );
```

和 lambda 表达式一样，`std::bind` 产生的是函数对象。我把 `std::bind` 返回的函数对象称为 bind 对象（bind object）。`std::bind` 的第一个实参是一个可调用对象，随后的实参表示要传给该对象的值。

一个 bind 对象含有传给 `std::bind` 的所有实参的副本。对于每个左值实参，bind 对象中对应的对象是被拷贝构造的；对于每个右值实参，则是被移动构造的。在这个例子中，第二个实参是右值（`std::move` 的结果——见条款 23），所以 `data` 被移动构造进 bind 对象。这次移动构造正是模拟移动捕获的关键所在，因为把右值移动进 bind 对象，正是我们绕过「无法把右值移动进 C++11 闭包」这一限制的办法。

当一个 bind 对象被「调用」时（即调用它的函数调用运算符时），它存储的实参被传给最初传给 `std::bind` 的那个可调用对象。在这个例子中，这意味着当 `func`（这个 bind 对象）被调用时，`func` 内部那份移动构造出来的 `data` 副本会作为实参传给当初传给 `std::bind` 的那个 lambda。

这个 lambda 与我们在 C++14 中会用的 lambda 相同，只不过增加了一个形参 `data`，用来对应我们那个伪移动捕获的对象。这个形参是对 bind 对象中 `data` 副本的左值引用。（它不是右值引用，因为虽然用来初始化 `data` 副本的表达式——「`std::move(data)`」——是右值，但 `data` 的副本本身是左值。）于是，lambda 内部对 `data` 的使用，作用在 bind 对象中那份移动构造出来的 `data` 副本上。

默认情况下，由 lambda 生成的闭包类中的 `operator()` 成员函数是 `const` 的。其效果是：在 lambda 体内，闭包中的所有数据成员都被当作 `const`。然而，bind 对象中那份移动构造出来的 `data` 副本并不是 `const` 的，所以为了防止这份 `data` 副本在 lambda 内部被修改，该 lambda 的形参被声明为 const 引用（reference-to-`const`）。如果该 lambda 被声明为 `mutable`，其闭包类中的 `operator()` 就不会被声明为 `const`，那时在该 lambda 的形参声明中省略 `const` 才是合适的：

```cpp
auto func =
    std::bind(                                  // C++11 对
        [](std::vector<double>& data) mutable   // 初始化捕获的模拟，
        { /* 对 data 的使用 */ },               // 针对 mutable lambda
        std::move(data)
    );
```

因为一个 bind 对象存储了传给 `std::bind` 的所有实参的副本，所以我们这个例子中的 bind 对象含有它的第一个实参——即那个 lambda 所产生的闭包——的一份副本。于是该闭包的生存期与这个 bind 对象的生存期相同。这一点很重要，因为它意味着：只要闭包还存在，那个含有伪移动捕获对象的 bind 对象就也存在。

如果这是你第一次接触 `std::bind`，那么在上述讨论的全部细节各就各位之前，你可能需要查阅你手头最喜欢的 C++11 参考书。即便如此，下面这些基本要点应当是清楚的：

- 把对象移动构造进 C++11 闭包是不可能的，但把对象移动构造进 C++11 的 bind 对象是可能的。
- 在 C++11 中模拟移动捕获，就是先把对象移动构造进一个 bind 对象，再以引用方式把那个移动构造出来的对象传给该 lambda。
- 因为 bind 对象的生存期与闭包的生存期相同，所以可以像对待闭包中的对象那样对待 bind 对象中的对象。

作为使用 `std::bind` 模拟移动捕获的第二个例子，下面是我们在前面见过的、在闭包中创建 `std::unique_ptr` 的 C++14 代码：

```cpp
auto func = [pw = std::make_unique<Widget>()]   // 同前，
            { return pw->isValidated()          // 在闭包中
              && pw->isArchived(); };           // 创建 pw
```

而下面是它的 C++11 模拟：

```cpp
auto func = std::bind(
    [](const std::unique_ptr<Widget>& pw)
    { return pw->isValidated()
      && pw->isArchived(); },
    std::make_unique<Widget>()
);
```

颇具讽刺意味的是，我正在演示如何用 `std::bind` 绕过 C++11 中 lambda 的限制，而条款 34 却主张用 lambda 取代 `std::bind`。不过，那一条款说明了在 C++11 中有一些场合 `std::bind` 仍可派上用场，而这里正是其中之一。（在 C++14 中，初始化捕获和 `auto` 形参之类的特性消除了那些场合。）

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 使用 C++14 的初始化捕获把对象移入闭包。
    - 在 C++11 中，通过手写类或 `std::bind` 来模拟初始化捕获。
