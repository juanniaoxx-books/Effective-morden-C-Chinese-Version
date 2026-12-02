# 条款 3　理解 decltype {#emc-03}

<div class="chap-en">卷二《Effective Modern C++》 · 第 1 章 类型推导 · Item 3</div>
<div class="chap-meta"><span>约 2639 字</span><span>阅读约 6 分钟</span><span>13 个代码块</span></div>

!!! abstract "本条要点"
    `decltype` 通常会原样报出你给它的名字或表达式的类型，不做任何修改，因此它最常见的用途是声明返回类型取决于形参类型的函数模板。例外之处在于：对名字之外的左值表达式，`decltype` 总是报出 `T&`。C++14 的 `decltype(auto)` 正是用 `decltype` 的规则来推导类型，代价是书写上的细微差别也可能改变推导结果。

`decltype` 是个古怪的东西。给定一个名字或一个表达式，`decltype` 会告诉你该名字或该表达式的类型。通常，它告诉你的正是你预料的。不过偶尔，它给出的结果会让你摸不着头脑，只能去翻参考书或上问答网站寻求启示。

我们从典型情形开始——那些不藏任何意外的情形。与模板和 `auto` 的类型推导中所发生的情形（见条款 1 和条款 2）相反，`decltype` 通常原样复述你给它的名字或表达式的确切类型：

```cpp
const int i = 0;                          // decltype(i) 是 const int

bool f(const Widget& w);                  // decltype(w) 是 const Widget&，
                                          // decltype(f) 是 bool(const Widget&)

struct Point {
  int x, y;                               // decltype(Point::x) 是 int
};                                        // decltype(Point::y) 是 int

Widget w;                                 // decltype(w) 是 Widget

if (f(w)) …                               // decltype(f(w)) 是 bool

template<typename T>                      // std::vector 的简化版
class vector {
public:
  …
  T& operator[](std::size_t index);
  …
};

vector<int> v;                            // decltype(v) 是 vector<int>
…
if (v[0] == 0) …                          // decltype(v[0]) 是 int&
```

看到了吗？毫无意外。

在 C++11 中，`decltype` 的主要用途也许是声明这样的函数模板：函数的返回类型取决于其形参类型。举例来说，假设我们想写一个函数，它接受一个支持用方括号索引（即使用「`[]`」）的容器和一个索引，然后在返回索引操作的结果之前对用户进行认证。函数的返回类型应当与索引操作返回的类型相同。

对元素类型为 `T` 的容器，`operator[]` 通常返回 `T&`。例如 `std::deque` 就是如此，而 `std::vector` 几乎总是如此。然而对于 `std::vector<bool>`，`operator[]` 返回的不是 `bool&`。相反，它返回一个全新的对象。这种情况的来龙去脉在条款 6 中探讨，但这里重要的是：容器的 `operator[]` 返回的类型取决于容器本身。

`decltype` 使表达这一点变得容易。下面是我们想写的模板的初版，展示了用 `decltype` 计算返回类型。这个模板还需要一点改进，但我们先放一放：

```cpp
template<typename Container, typename Index>      // 可用，但
auto authAndAccess(Container& c, Index i)         // 仍需
-> decltype(c[i])                                 // 改进
{
  authenticateUser();
  return c[i];
}
```

函数名之前的 `auto` 与类型推导毫无关系。它表示正在使用 C++11 的尾置返回类型（trailing return type）语法，也就是说，函数的返回类型将声明在形参列表之后（在「`->`」之后）。尾置返回类型的好处是，函数的形参可以用在返回类型的说明中。例如在 `authAndAccess` 中，我们用 `c` 和 `i` 来指定返回类型。如果我们按传统方式把返回类型放在函数名之前，`c` 和 `i` 就不可用了，因为它们尚未声明。

有了这个声明，`authAndAccess` 返回的就是对传入容器应用 `operator[]` 所返回的类型，正是我们想要的。

C++11 允许推导单语句 lambda 的返回类型，C++14 把这一点扩展到所有 lambda 和所有函数，包括含有多条语句的函数。对 `authAndAccess` 而言，这意味着在 C++14 中我们可以省略尾置返回类型，只留下前面的 `auto`。用这种声明形式，`auto` 确实意味着将进行类型推导。特别是，它意味着编译器将从函数的实现中推导函数的返回类型：

```cpp
template<typename Container, typename Index>      // C++14；
auto authAndAccess(Container& c, Index i)         // 并不完全
{                                                 // 正确
  authenticateUser();
  return c[i];                                    // 返回类型由 c[i] 推导
}
```

条款 2 解释说，对于返回类型说明为 `auto` 的函数，编译器采用模板类型推导。在这里，这就有问题了。如我们所讨论的，对大多数元素类型为 `T` 的容器，`operator[]` 返回 `T&`，但条款 1 解释说，在模板类型推导过程中，初始化表达式的引用属性会被忽略。想想这对下面这段客户端代码意味着什么：

```cpp
std::deque<int> d;
…
authAndAccess(d, 5) = 10;                 // 认证用户，返回 d[5]，
                                          // 然后给它赋 10；
                                          // 这无法编译！
```

这里 `d[5]` 返回 `int&`，但 `authAndAccess` 的 `auto` 返回类型推导会剥掉引用，从而得到返回类型 `int`。那个 `int` 作为函数的返回值是一个右值，于是上面的代码试图把 10 赋给一个右值 `int`。这在 C++ 中是被禁止的，所以代码无法编译。

要让 `authAndAccess` 按我们希望的方式工作，我们需要为其返回类型使用 `decltype` 类型推导，也就是指明 `authAndAccess` 应当返回与表达式 `c[i]` 完全相同的类型。C++ 的守护者们预见到在某些推导类型的场合需要使用 `decltype` 类型推导规则，于是在 C++14 中通过 `decltype(auto)` 说明符使之成为可能。初看似乎自相矛盾（`decltype` 和 `auto`？），实际上完全合理：`auto` 说明类型将被推导，而 `decltype` 说明推导过程中应使用 `decltype` 的规则。于是我们可以这样写 `authAndAccess`：

```cpp
template<typename Container, typename Index>      // C++14；可用，
decltype(auto)                                    // 但
authAndAccess(Container& c, Index i)              // 仍需
{                                                 // 改进
  authenticateUser();
  return c[i];
}
```

现在 `authAndAccess` 会真正返回 `c[i]` 所返回的东西。特别是，对于 `c[i]` 返回 `T&` 这一常见情形，`authAndAccess` 也将返回 `T&`；而对于 `c[i]` 返回对象这一不常见的情形，`authAndAccess` 也将返回对象。

`decltype(auto)` 的用途不限于函数返回类型。当你想把 `decltype` 类型推导规则应用于初始化表达式时，用它声明变量也很方便：

```cpp
Widget w;
const Widget& cw = w;

auto myWidget1 = cw;                      // auto 类型推导：
                                          // myWidget1 的类型是 Widget

decltype(auto) myWidget2 = cw;            // decltype 类型推导：
                                          // myWidget2 的类型是
                                          // const Widget&
```

但有两件事在困扰你，我知道。一件是我提到却尚未描述的、对 `authAndAccess` 的改进。我们现在就来处理它。

再看一下 C++14 版 `authAndAccess` 的声明：

```cpp
template<typename Container, typename Index>
decltype(auto) authAndAccess(Container& c, Index i);
```

容器是按「指向非 const 的左值引用」传递的，因为返回容器中某个元素的引用，允许客户端修改该容器。但这意味着无法把右值容器传给这个函数。右值不能绑定到左值引用（除非是「指向 const 的左值引用」，而这里不是这种情况）。

诚然，把右值容器传给 `authAndAccess` 属于边缘情况。右值容器作为临时对象，通常会在包含对 `authAndAccess` 调用的那条语句结束时被销毁，这意味着对该容器中某个元素的引用（这通常正是 `authAndAccess` 会返回的东西）在创建它的那条语句结束时就会悬空。不过，把临时对象传给 `authAndAccess` 仍可能是有意义的。例如，客户端可能只是想复制临时容器中某个元素：

```cpp
std::deque<std::string> makeStringDeque();  // 工厂函数

// 复制 makeStringDeque 返回的 deque 的第 5 个元素
auto s = authAndAccess(makeStringDeque(), 5);
```

要支持这种用法，我们就需要修改 `authAndAccess` 的声明，使其同时接受左值和右值。重载可以做到（一个重载声明左值引用形参，另一个声明右值引用形参），但那样我们就有两个函数要维护。避免这一点的办法是让 `authAndAccess` 使用一个既能绑定左值又能绑定右值的引用形参，而条款 24 解释说，这正是万能引用所做的事。因此 `authAndAccess` 可以这样声明：

```cpp
template<typename Container, typename Index>      // c 现在是
decltype(auto) authAndAccess(Container&& c,       // 万能
                             Index i);            // 引用
```

在这个模板中，我们不知道自己在操作什么类型的容器，这意味着我们同样不知道它所用的索引对象的类型。对未知类型的对象采用按值传递，通常要冒不必要的复制带来的性能损失、对象切片（见条款 41）带来的行为问题，以及被同事嘲笑的风险，但对于容器索引，仿照标准库对索引值的做法（例如 `std::string`、`std::vector` 和 `std::deque` 的 `operator[]`）似乎是合理的，所以我们对它们仍采用按值传递。

不过，我们需要更新模板的实现，使其符合条款 25 的告诫：对万能引用施加 `std::forward`：

```cpp
template<typename Container, typename Index>      // 最终
decltype(auto)                                    // 的 C++14
authAndAccess(Container&& c, Index i)             // 版本
{
  authenticateUser();
  return std::forward<Container>(c)[i];
}
```

这应该能满足我们的一切需要，但它要求 C++14 编译器。如果你没有，就需要使用模板的 C++11 版本。它与 C++14 版本相同，只是你必须自己指定返回类型：

```cpp
template<typename Container, typename Index>      // 最终
auto                                              // 的 C++11
authAndAccess(Container&& c, Index i)             // 版本
-> decltype(std::forward<Container>(c)[i])
{
  authenticateUser();
  return std::forward<Container>(c)[i];
}
```

另一个可能一直挠着你的问题，是我在本条开头说过的那句话：`decltype` 几乎总是产生你预料的类型，它很少带来意外。说实话，除非你是重度投入的库实现者，否则不太会碰到这些规则的例外。

要充分理解 `decltype` 的行为，你必须熟悉几个特殊情况。其中大多数太晦涩，不值得在这样一本书里讨论，但考察其中一个，既能让人洞察 `decltype`，也能洞察它的用法。

把 `decltype` 应用于一个名字，得到的是该名字的声明类型。名字是左值表达式，但这不影响 `decltype` 的行为。然而对于比名字更复杂的左值表达式，`decltype` 会确保报出的类型始终是左值引用。也就是说，如果一个不是名字的左值表达式类型为 `T`，`decltype` 会报出类型 `T&`。这很少有实际影响，因为大多数左值表达式的类型本身就带有左值引用限定。例如，返回左值的函数总是返回左值引用。

然而，这种行为有一个值得注意的含义。在

```cpp
int x = 0;
```

中，`x` 是一个变量的名字，所以 `decltype(x)` 是 `int`。但把名字 `x` 用括号括起来——「`(x)`」——得到的是比名字更复杂的表达式。作为名字，`x` 是左值，而 C++ 规定表达式 `(x)` 也是左值。因此 `decltype((x))` 是 `int&`。给一个名字加上括号，就能改变 `decltype` 为它报出的类型！

在 C++11 中，这不过是个奇闻，但结合 C++14 对 `decltype(auto)` 的支持，它意味着你写 `return` 语句的方式中一个看似微不足道的改变，就可能影响函数的推导类型：

```cpp
decltype(auto) f1()
{
  int x = 0;
  …
  return x;                               // decltype(x) 是 int，所以 f1 返回 int
}

decltype(auto) f2()
{
  int x = 0;
  …
  return (x);                             // decltype((x)) 是 int&，所以 f2 返回 int&
}
```

注意，`f2` 不仅返回类型与 `f1` 不同，它还返回了一个局部变量的引用！这种代码会让你搭上通往未定义行为的特快列车——你当然不想在车上。

主要的教训是：使用 `decltype(auto)` 时要格外小心。在被推导类型的表达式中，看似无关紧要的细节就可能影响 `decltype(auto)` 报出的类型。为确保推导出的类型是你所期望的，请使用条款 4 中描述的技术。

同时，不要忽略更大的图景。诚然，`decltype`（无论单用还是与 `auto` 结合）偶尔会带来类型推导上的意外，但这不是常态。通常，`decltype` 产生你期望的类型。当 `decltype` 应用于名字时尤其如此，因为在这种情况下，`decltype` 做的正是它听起来该做的事：报出该名字的声明类型。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `decltype` 几乎总是原样给出变量或表达式的类型，不做任何修改。
    - 对于类型为 `T` 且不是名字的左值表达式，`decltype` 总是报出 `T&`。
    - C++14 支持 `decltype(auto)`，它和 `auto` 一样从初始化器推导类型，但使用 `decltype` 的规则进行推导。
