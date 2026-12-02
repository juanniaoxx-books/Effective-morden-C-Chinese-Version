# 条款 2　理解 auto 类型推导 {#emc-02}

<div class="chap-en">卷二《Effective Modern C++》 · 第 1 章 类型推导 · Item 2</div>
<div class="chap-meta"><span>约 1977 字</span><span>阅读约 5 分钟</span><span>19 个代码块</span></div>

!!! abstract "本条要点"
    `auto` 类型推导（auto type deduction）基本上就是模板类型推导：`auto` 扮演模板中 `T` 的角色，而变量的类型说明符扮演 `ParamType` 的角色。唯一的例外是花括号初始化器——`auto` 假定它表示一个 `std::initializer_list`，模板类型推导则不作此假定。还要记住，函数返回类型和 lambda 形参中的 `auto` 采用的是模板类型推导，而不是 `auto` 类型推导。

如果你读过条款 1 中关于模板类型推导的内容，那么关于 `auto` 类型推导你需要知道的几乎就全知道了，因为除了一个奇怪的例外，`auto` 类型推导就是模板类型推导。但这怎么可能呢？模板类型推导涉及模板、函数和形参，而 `auto` 与这些东西一个都不沾边。

确实如此，但这无关紧要。模板类型推导与 `auto` 类型推导之间存在直接的映射关系。字面意义上，存在一种从前者到后者的算法式转换。

在条款 1 中，是用这个一般形式的函数模板来解释模板类型推导的：

```cpp
template<typename T>
void f(ParamType param);
```

以及这个一般形式的调用：

```cpp
f(expr);                                    // 用某个表达式调用 f
```

在调用 `f` 时，编译器用 `expr` 为 `T` 和 `ParamType` 推导类型。当用 `auto` 声明变量时，`auto` 扮演模板中 `T` 的角色，而变量的类型说明符则充当 `ParamType`。这展示起来比描述起来容易，所以考虑这个例子：

```cpp
auto x = 27;
```

这里，`x` 的类型说明符就是 `auto` 本身。另一方面，在这个声明中，

```cpp
const auto cx = x;
```

类型说明符是 `const auto`。而在这里，

```cpp
const auto& rx = x;
```

类型说明符是 `const auto&`。要推导这些例子中 `x`、`cx` 和 `rx` 的类型，编译器会表现得好像每个声明都对应一个模板，并且有一次用相应初始化表达式对该模板的调用：

```cpp
template<typename T>                        // x 类型推导用的
void func_for_x(T param);                   // 概念性模板

func_for_x(27);                             // 概念性调用：param 的
                                            // 推导类型就是 x 的类型

template<typename T>                        // cx 类型推导用的
void func_for_cx(const T param);            // 概念性模板

func_for_cx(x);                             // 概念性调用：param 的
                                            // 推导类型就是 cx 的类型

template<typename T>                        // rx 类型推导用的
void func_for_rx(const T& param);           // 概念性模板

func_for_rx(x);                             // 概念性调用：param 的
                                            // 推导类型就是 rx 的类型
```

正如我所说，为 `auto` 推导类型，除了一个例外（我们很快会讨论），与为模板推导类型相同。

条款 1 根据 `ParamType`（一般函数模板中 `param` 的类型说明符）的特征，把模板类型推导分为三种情况。在使用 `auto` 的变量声明中，类型说明符取代了 `ParamType` 的位置，因此这里也有三种情况：

- 情况 1：类型说明符是指针或引用，但不是万能引用。

- 情况 2：类型说明符是万能引用。

- 情况 3：类型说明符既不是指针也不是引用。

我们已经见过情况 1 和情况 3 的例子：

```cpp
auto x = 27;                                // 情况 3（x 既不是指针也不是引用）
const auto cx = x;                          // 情况 3（cx 也不是）
const auto& rx = x;                         // 情况 1（rx 是非万能引用）
```

情况 2 的工作方式如你所料：

```cpp
auto&& uref1 = x;                           // x 是 int 且是左值，
                                            // 所以 uref1 的类型是 int&
auto&& uref2 = cx;                          // cx 是 const int 且是左值，
                                            // 所以 uref2 的类型是 const int&
auto&& uref3 = 27;                          // 27 是 int 且是右值，
                                            // 所以 uref3 的类型是 int&&
```

条款 1 最后讨论了数组名和函数名在非引用类型说明符下如何退化为指针。这在 `auto` 类型推导中同样发生：

```cpp
const char name[] =                         // name 的类型是 const char[13]
  "R. N. Briggs";
auto arr1 = name;                           // arr1 的类型是 const char*
auto& arr2 = name;                          // arr2 的类型是
                                            // const char (&)[13]
```

```cpp
void someFunc(int, double);                 // someFunc 是一个函数；
                                            // 类型是 void(int, double)

auto func1 = someFunc;                      // func1 的类型是
                                            // void (*)(int, double)
auto& func2 = someFunc;                     // func2 的类型是
                                            // void (&)(int, double)
```

如你所见，`auto` 类型推导的工作方式与模板类型推导一样。它们本质上是同一枚硬币的两面。

除了它们唯一的不同之处。我们先来观察一个事实：如果你想声明一个初值为 27 的 `int`，C++98 给你两种语法选择：

```cpp
int x1 = 27;
int x2(27);
```

C++11 通过其对统一初始化（uniform initialization）的支持，又增加了这些：

```cpp
int x3 = { 27 };
int x4{ 27 };
```

总共四种语法，但结果只有一个：一个值为 27 的 `int`。

但正如条款 5 所解释的，用 `auto` 而不是固定类型声明变量有诸多好处，所以把上面这些变量声明中的 `int` 换成 `auto` 会不错。直截了当的文本替换得到这样的代码：

```cpp
auto x1 = 27;
auto x2(27);
auto x3 = { 27 };
auto x4{ 27 };
```

这些声明都能编译，但它们的含义与它们所替代的那些声明并不相同。前两条语句确实声明了一个 `int` 类型的变量，值为 27。然而后两条声明的是一个 `std::initializer_list<int>` 类型的变量，其中包含一个值为 27 的元素！

```cpp
auto x1 = 27;                               // 类型是 int，值是 27
auto x2(27);                                // 同上
auto x3 = { 27 };                           // 类型是 std::initializer_list<int>，
                                            // 值是 { 27 }
auto x4{ 27 };                              // 同上
```

这是由于 `auto` 的一条特殊类型推导规则。当用 `auto` 声明的变量的初始化器被花括号包围时，推导出的类型是 `std::initializer_list`。如果这样的类型无法推导出来（例如，因为花括号初始化器中的值类型不同），代码将被拒绝：

```cpp
auto x5 = { 1, 2, 3.0 };                    // 错误！无法为
                                            // std::initializer_list<T> 推导 T
```

正如注释所示，这种情况下类型推导会失败，但重要的是要认识到，这里实际上发生了两种类型推导。一种源自 `auto` 的使用：`x5` 的类型必须被推导。由于 `x5` 的初始化器在花括号中，`x5` 必须被推导为 `std::initializer_list`。但 `std::initializer_list` 是一个模板。实例化形式是某个类型 `T` 的 `std::initializer_list<T>`，这意味着 `T` 的类型也必须被推导。这种推导属于这里发生的第二种类型推导的范畴：模板类型推导。在这个例子里，那种推导失败了，因为花括号初始化器中的值不具有单一类型。

对花括号初始化器的处理，是 `auto` 类型推导与模板类型推导唯一的差异。当用花括号初始化器初始化一个 `auto` 声明的变量时，推导出的类型是 `std::initializer_list` 的一个实例。但如果把同样的初始化器传给对应的模板，类型推导会失败，代码会被拒绝：

```cpp
auto x = { 11, 23, 9 };                     // x 的类型是
                                            // std::initializer_list<int>

template<typename T>                        // 形参声明等价于
void f(T param);                            // x 的声明

f({ 11, 23, 9 });                           // 错误！无法为 T 推导类型
```

然而，如果你在模板中指明 `param` 是某个未知类型 `T` 的 `std::initializer_list<T>`，模板类型推导就会推导出 `T` 是什么：

```cpp
template<typename T>
void f(std::initializer_list<T> initList);

f({ 11, 23, 9 });                           // T 被推导为 int，initList 的类型
                                            // 是 std::initializer_list<int>
```

所以 `auto` 与模板类型推导之间唯一真正的差异是：`auto` 假定花括号初始化器表示一个 `std::initializer_list`，而模板类型推导不作此假定。

你可能想知道，为什么 `auto` 类型推导对花括号初始化器有特殊规则，而模板类型推导没有。我自己也想知道。唉，我一直没能找到令人信服的解释。但规则就是规则，这意味着你必须记住：如果你用 `auto` 声明变量，并用花括号初始化器初始化它，推导出的类型将始终是 `std::initializer_list`。如果你信奉统一初始化的哲学——习惯性地把初始化值放进花括号里——特别要记住这一点。C++11 编程中的一个经典错误，就是本想声明别的东西，却意外声明了一个 `std::initializer_list` 变量。这个陷阱是某些开发者只在不得不加花括号时才加花括号的原因之一。（什么时候不得不加，在条款 7 中讨论。）

对 C++11 而言，故事到此为止，但对 C++14 而言，故事还在继续。C++14 允许 `auto` 表示函数的返回类型应被推导（见条款 3），而 C++14 的 lambda 可以在形参声明中使用 `auto`。然而，这些 `auto` 的用法采用的是模板类型推导，而不是 `auto` 类型推导。所以，一个返回类型为 `auto` 的函数如果返回花括号初始化器，就无法编译：

```cpp
auto createInitList()
{
  return { 1, 2, 3 };                       // 错误：无法为
}                                           // { 1, 2, 3 } 推导类型
```

在 C++14 lambda 的形参类型说明中使用 `auto` 时也是如此：

```cpp
std::vector<int> v;
…
auto resetV =
  [&v](const auto& newValue) { v = newValue; };  // C++14
…
resetV({ 1, 2, 3 });                        // 错误！无法为
                                            // { 1, 2, 3 } 推导类型
```

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `auto` 类型推导通常与模板类型推导相同，但 `auto` 类型推导假定花括号初始化器表示一个 `std::initializer_list`，而模板类型推导不作此假定。
    - 函数返回类型或 lambda 形参中的 `auto` 意味着采用模板类型推导，而不是 `auto` 类型推导。
