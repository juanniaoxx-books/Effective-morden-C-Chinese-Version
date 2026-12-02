# 条款 28　理解引用折叠 {#emc-28}

<div class="chap-en">卷二《Effective Modern C++》 · 第 5 章 右值引用、移动语义与完美转发 · Item 28</div>
<div class="chap-meta"><span>约 2406 字</span><span>阅读约 6 分钟</span><span>24 个代码块</span></div>

!!! abstract "本条要点"
    当左值实参传给万能引用时，`T` 被推导为左值引用，代入 `T&&` 后就成了 C++ 不允许的「引用的引用」。编译器会在模板实例化、`auto` 类型生成、`typedef` 与别名声明的创建和使用，以及 `decltype` 这四种语境中把多余的那层引用折叠掉：两层引用中只要有一层是左值引用，结果就是左值引用；只有两层都是右值引用时，结果才是右值引用。万能引用正是「处于这类语境中、且类型推导区分左值与右值」的右值引用，而 `std::forward` 的实现也正是靠引用折叠，才能把左值原样返回、把右值转成右值。

条款 23 指出，当实参传给模板函数时，为模板形参推导出的类型编码了该实参是左值还是右值。那一款没有提到的是，这只在实参用于初始化一个万能引用（universal reference）形参时才成立；不过这一省略是有充分理由的：万能引用直到条款 24 才被介绍。把关于万能引用与左值/右值编码的这些观察合在一起，就意味着对于下面这个模板，

```cpp
template<typename T>
void func(T&& param);
```

推导出的模板形参 `T` 将编码传给 `param` 的实参是左值还是右值。

编码机制很简单。当左值作为实参传入时，`T` 被推导为左值引用。当右值传入时，`T` 被推导为非引用类型。（注意这种不对称：左值被编码为左值引用，而右值被编码为非引用。）于是：

```cpp
Widget widgetFactory();                       // 返回右值的函数
Widget w;                                     // 一个变量（左值）
func(w);                                      // 以左值调用 func；T 被推导
                                              // 为 Widget&
func(widgetFactory());                        // 以右值调用 func；T 被推导
                                              // 为 Widget
```

在对 `func` 的两次调用中，传入的都是一个 `Widget`，但由于一个 `Widget` 是左值、另一个是右值，模板形参 `T` 推导出的类型不同。正如我们马上就会看到的，正是这一点决定了万能引用究竟成为右值引用还是左值引用，它也是 `std::forward` 完成其工作的底层机制。

在更仔细地考察 `std::forward` 和万能引用之前，我们必须指出，C++ 中引用的引用是非法的。你若试图声明一个，编译器会训斥你：

```cpp
int x;
…
auto& & rx = x;     // 错误！不能声明引用的引用
```

但请考虑当左值传给接受万能引用的函数模板时会发生什么：

```cpp
template<typename T>
void func(T&& param);     // 和以前一样

func(w);                  // 以左值调用 func；
                          // T 被推导为 Widget&
```

如果我们取出为 `T` 推导出的类型（即 `Widget&`）并用它来实例化模板，就得到：

```cpp
void func(Widget& && param);
```

引用的引用！可编译器却毫无抗议。我们从条款 24 知道，由于万能引用 `param` 是用左值初始化的，`param` 的类型应当是左值引用；但编译器是如何从「取出 `T` 的推导类型并把它代入模板」得到下面这个最终函数签名的呢？

```cpp
void func(Widget& param);
```

答案是引用折叠（reference collapsing）。是的，你被禁止声明引用的引用，但编译器可以在特定语境中产生它们，模板实例化就是其中之一。当编译器生成引用的引用时，接下来发生什么由引用折叠来决定。

引用只有两种（左值和右值），所以引用的引用共有四种可能的组合（左值对左值、左值对右值、右值对左值、右值对右值）。如果在允许这样做（例如模板实例化期间）的语境中出现引用的引用，这些引用就按如下规则折叠成单个引用：只要两层引用中有一层是左值引用，结果就是左值引用。否则（即两者都是右值引用）结果就是右值引用。

在上面的例子里，把推导类型 `Widget&` 代入模板 `func`，得到的是「右值引用到左值引用」，而引用折叠规则告诉我们，结果是左值引用。

引用折叠是让 `std::forward` 得以工作的关键一环。正如条款 25 所解释的，`std::forward` 施加于万能引用形参，所以常见的使用方式是这样的：

```cpp
template<typename T>
void f(T&& fParam)
{
    …                                       // 做些工作
    someFunc(std::forward<T>(fParam));      // 把 fParam 转发给
}                                           // someFunc
```

由于 `fParam` 是万能引用，我们知道类型形参 `T` 将编码传给 `f` 的实参（即用于初始化 `fParam` 的那个表达式）是左值还是右值。`std::forward` 的任务是：当且仅当 `T` 编码表明传给 `f` 的实参是右值时（即 `T` 是非引用类型时），把 `fParam`（一个左值）转换成右值。

下面就是 `std::forward` 实现这件事的一种方式：

```cpp
template<typename T>                                // 位于
T&& forward(typename                                // 命名空间
            remove_reference<T>::type& param)       // std 中
{
    return static_cast<T&&>(param);
}
```

这并不完全符合标准（我省略了几个接口细节），但就理解 `std::forward` 的行为而言，这些差别无关紧要。

假设传给 `f` 的实参是 `Widget` 类型的左值。`T` 将被推导为 `Widget&`，对 `std::forward` 的调用将实例化为 `std::forward<Widget&>`。把 `Widget&` 代入 `std::forward` 的实现，得到：

```cpp
Widget& && forward(typename
                   remove_reference<Widget&>::type& param)
{ return static_cast<Widget& &&>(param); }
```

类型特征 `std::remove_reference<Widget&>::type` 产出 `Widget`（见条款 9），于是 `std::forward` 变成：

```cpp
Widget& && forward(Widget& param)
{ return static_cast<Widget& &&>(param); }
```

引用折叠同样作用于返回类型和那次转换，结果就是此次调用中 `std::forward` 的最终版本：

```cpp
Widget& forward(Widget& param)                  // 仍然位于
{ return static_cast<Widget&>(param); }         // 命名空间 std 中
```

如你所见，当左值实参传给函数模板 `f` 时，`std::forward` 被实例化成接受并返回左值引用。`std::forward` 内部的转换什么也不做，因为 `param` 的类型已经是 `Widget&`，把它转换成 `Widget&` 毫无效果。因此，传给 `std::forward` 的左值实参将返回一个左值引用。按照定义，左值引用就是左值，所以把左值传给 `std::forward` 会导致返回左值，正合其应有的行为。

现在假设传给 `f` 的实参是 `Widget` 类型的右值。在这种情况下，为 `f` 的类型形参 `T` 推导出的类型就是 `Widget`。于是 `f` 内部对 `std::forward` 的调用就是 `std::forward<Widget>`。把 `Widget` 代入 `std::forward` 的实现，得到：

```cpp
Widget&& forward(typename
                 remove_reference<Widget>::type& param)
{ return static_cast<Widget&&>(param); }
```

把 `std::remove_reference` 作用于非引用类型 `Widget`，得到的类型与输入相同（`Widget`），所以 `std::forward` 变成：

```cpp
Widget&& forward(Widget& param)
{ return static_cast<Widget&&>(param); }
```

这里没有引用的引用，因此没有引用折叠，这就是此次调用中 `std::forward` 最终实例化的版本。

从函数返回的右值引用被定义为右值，所以在这种情况下，`std::forward` 会把 `f` 的形参 `fParam`（一个左值）变成右值。最终结果是：传给 `f` 的右值实参将以右值的形式转发给 `someFunc`，这正是应该发生的事。在 C++14 中，由于有了 `std::remove_reference_t`，`std::forward` 可以写得略微简洁一些：

```cpp
template<typename T>                            // C++14；仍然位于
T&& forward(remove_reference_t<T>& param)       // 命名空间 std 中
{
    return static_cast<T&&>(param);
}
```

引用折叠发生在四种语境中。第一种也是最常见的一种是模板实例化。第二种是 `auto` 变量的类型生成。细节与模板基本一样，因为 `auto` 变量的类型推导与模板的类型推导基本一样（见条款 2）。再考虑本条前面那个例子：

```cpp
Widget widgetFactory();                       // 返回右值的函数
Widget w;                                     // 一个变量（左值）
func(w);                                      // 以左值调用 func；T 被推导
                                              // 为 Widget&
func(widgetFactory());                        // 以右值调用 func；T 被推导
                                              // 为 Widget
```

这可以用 `auto` 的形式来模仿。声明

```cpp
auto&& w1 = w;
```

用左值初始化 `w1`，因此为 `auto` 推导出的类型是 `Widget&`。把 `Widget&` 代入 `w1` 声明中的 `auto`，得到下面这段引用的引用代码，

```cpp
Widget& && w1 = w;
```

它经过引用折叠后变成

```cpp
Widget& w1 = w;
```

结果，`w1` 是一个左值引用。

另一方面，下面这个声明，

```cpp
auto&& w2 = widgetFactory();
```

用右值初始化 `w2`，导致为 `auto` 推导出非引用类型 `Widget`。用 `Widget` 替换 `auto`，就得到：

```cpp
Widget&& w2 = widgetFactory();
```

这里没有引用的引用，所以我们到此为止；`w2` 是一个右值引用。

现在我们有能力真正理解条款 24 引入的万能引用了。万能引用并不是一种新的引用，它实际上就是在同时满足两个条件的语境中的右值引用：

- 类型推导区分左值和右值。类型 `T` 的左值被推导为 `T&` 类型，而类型 `T` 的右值推导出的类型是 `T`。

- 发生引用折叠。

万能引用这个概念很有用，因为它让你不必去辨认引用折叠语境的存在，不必在脑子里为左值和右值分别推导不同的类型，也不必在把推导类型代入它们所处的语境之后再去应用引用折叠规则。

我说过这样的语境有四种，但到现在只讨论了两种：模板实例化和 `auto` 类型生成。第三种是 `typedef` 和别名声明（alias declaration）的生成与使用（见条款 9）。如果在创建或求值一个 `typedef` 的过程中出现了引用的引用，引用折叠就会介入，把它们消除掉。例如，假设我们有一个 `Widget` 类模板，其中内嵌了一个表示右值引用类型的 `typedef`，

```cpp
template<typename T>
class Widget {
public:
    typedef T&& RvalueRefToT;
    …
};
```

并假设我们用一个左值引用类型来实例化 `Widget`：

```cpp
Widget<int&> w;
```

把 `int&` 代入 `Widget` 模板中的 `T`，就得到如下 `typedef`：

```cpp
typedef int& && RvalueRefToT;
```

引用折叠把它化简为

```cpp
typedef int& RvalueRefToT;
```

这就清楚表明，我们为这个 `typedef` 挑的名字也许不像我们希望的那样贴切：当 `Widget` 用左值引用类型实例化时，`RvalueRefToT` 是一个左值引用的 `typedef`。

引用折叠发生的最后一种语境是 `decltype` 的使用。如果在分析一个涉及 `decltype` 的类型时出现了引用的引用，引用折叠就会启动并将其消除。（关于 `decltype` 的信息，见条款 3。）

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 引用折叠发生在四种语境中：模板实例化、`auto` 类型生成、`typedef` 与别名声明的创建与使用，以及 `decltype`。
    - 当编译器在引用折叠语境中生成引用的引用时，结果会变成单个引用。如果原来的两层引用中有一层是左值引用，结果就是左值引用；否则结果就是右值引用。
    - 万能引用是处于这样的语境中的右值引用：类型推导区分左值与右值，并且会发生引用折叠。
