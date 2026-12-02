# 条款 24　区分万能引用与右值引用 {#emc-24}

<div class="chap-en">卷二《Effective Modern C++》 · 第 5 章 右值引用、移动语义与完美转发 · Item 24</div>
<div class="chap-meta"><span>约 2160 字</span><span>阅读约 5 分钟</span><span>14 个代码块</span></div>

!!! abstract "本条要点"
    源码里的 `T&&` 并不总是右值引用。只有当类型推导发生、且声明形式恰好是 `T&&` 时，它才是万能引用（universal reference）；形如 `std::vector<T>&&` 或 `const T&&`，或者处在已实例化的模板（如 `push_back`）中而没有推导时，它就是普通的右值引用。万能引用用右值初始化就表现为右值引用，用左值初始化就表现为左值引用。

据说真相会让你获得自由，但在合适的情境下，一个精心编织的谎言同样能给人以解放。本条款就是这样一个谎言。不过，既然我们打交道的是软件，那就避开「谎言」这个词，改说本条款包含的是一种「抽象」吧。

要声明指向某个类型 `T` 的右值引用（rvalue reference），你写 `T&&`。因此，如果在源码中看到「`T&&`」，就认为看到的是右值引用，似乎也合情合理。唉，事情并没有那么简单：

```cpp
void f(Widget&& param);                // 右值引用
Widget&& var1 = Widget();              // 右值引用
auto&& var2 = var1;                    // 不是右值引用
template<typename T>
void f(std::vector<T>&& param);        // 右值引用
template<typename T>
void f(T&& param);                     // 不是右值引用
```

事实上，「`T&&`」有两种不同的含义。其一当然是右值引用。这类引用的行为完全如你所料：它们只绑定到右值，其主要的存在理由（raison d'être）在于指认那些可能被移动的对象。

「`T&&`」的另一种含义是「要么是右值引用，要么是左值引用」。这类引用在源码中看起来像右值引用（即「`T&&`」），但它们可以表现得如同左值引用（即「`T&`」）。这种双重性质使它们既能绑定到右值（像右值引用那样），也能绑定到左值（像左值引用那样）。此外，它们可以绑定到 `const` 或非 `const` 对象，可以绑定到 `volatile` 或非 `volatile` 对象，甚至可以绑定到既 `const` 又 `volatile` 的对象。它们几乎可以绑定到任何东西。如此空前灵活的引用值得拥有自己的名字。我称它们为万能引用（universal reference）。[^1]

万能引用出现在两种语境中。最常见的是函数模板形参，例如上面示例代码中的这个：

```cpp
template<typename T>
void f(T&& param);      // param 是一个万能引用
```

第二种语境是 `auto` 声明，包括上面示例代码中的这个：

```cpp
auto&& var2 = var1;     // var2 是一个万能引用
```

这两种语境的共同点，是类型推导（type deduction）的存在。在模板 `f` 中，`param` 的类型正在被推导；在 `var2` 的声明中，`var2` 的类型正在被推导。与之对比的是下面这些例子（同样来自上面的示例代码），其中没有类型推导。如果你看到「`T&&`」却没有类型推导，那你看到的就是右值引用：

```cpp
void f(Widget&& param);     // 没有类型推导；
                            // param 是右值引用
Widget&& var1 = Widget();   // 没有类型推导；
                            // var1 是右值引用
```

因为万能引用是引用，所以它们必须被初始化。万能引用的初始化式决定了它代表右值引用还是左值引用。如果初始化式是右值，该万能引用就对应右值引用。如果初始化式是左值，该万能引用就对应左值引用。对于作为函数形参的万能引用，初始化式在调用点提供：

```cpp
template<typename T>
void f(T&& param);          // param 是一个万能引用

Widget w;

f(w);                       // 向 f 传入左值；param 的类型是
                            // Widget&（即左值引用）
f(std::move(w));            // 向 f 传入右值；param 的类型是
                            // Widget&&（即右值引用）
```

一个引用要成为万能引用，类型推导是必要条件，但还不是充分条件。引用声明的*形式*也必须正确，而这种形式受到相当严格的约束：它必须恰好是「`T&&`」。再看看我们前面见过的示例代码中的这个例子：

```cpp
template<typename T>
void f(std::vector<T>&& param);     // param 是右值引用
```

调用 `f` 时，类型 `T` 会被推导（除非调用者显式指定它——这是个我们不必操心的边角情形）。但 `param` 的类型声明的形式不是「`T&&`」，而是「`std::vector<T>&&`」。这就排除了 `param` 是万能引用的可能。因此 `param` 是右值引用；如果你试图把左值传给 `f`，编译器会很乐意为你证实这一点：

```cpp
std::vector<int> v;

f(v);       // 错误！不能把左值绑定到
            // 右值引用
```

甚至仅仅一个 `const` 限定符的存在，就足以使一个引用不够格成为万能引用：

```cpp
template<typename T>
void f(const T&& param);    // param 是右值引用
```

如果你身处一个模板之中，看到某个函数形参的类型是「`T&&`」，你也许会以为可以假定它是万能引用。你不能。因为身处模板之中并不保证存在类型推导。考虑 `std::vector` 中的这个 `push_back` 成员函数：

```cpp
template<class T, class Allocator = allocator<T>>   // 来自 C++
class vector {                                      // 标准库
public:
    void push_back(T&& x);
    …
};
```

`push_back` 的形参当然具有万能引用应有的形式，但在这种情况下并没有类型推导。因为 `push_back` 不可能脱离某个特定的 `vector` 实例而存在，而那个实例的类型完全决定了 `push_back` 的声明。也就是说，写下

```cpp
std::vector<Widget> v;
```

会使 `std::vector` 模板被实例化成这样：

```cpp
class vector<Widget, allocator<Widget>> {
public:
    void push_back(Widget&& x);     // 右值引用
    …
};
```

现在你可以清楚地看到，`push_back` 没有采用类型推导。这个 `vector<T>` 的 `push_back`（有两个——该函数是重载的）总是声明一个类型为「指向 `T` 的右值引用」的形参。

相比之下，`std::vector` 中概念上类似的 `emplace_back` 成员函数*确实*采用了类型推导：

```cpp
template<class T, class Allocator = allocator<T>>   // 仍然来自
class vector {                                      // C++ 标准库
public:
    template <class... Args>
    void emplace_back(Args&&... args);
    …
};
```

这里，类型形参 `Args` 与 `vector` 的类型形参 `T` 相互独立，所以每次调用 `emplace_back` 时 `Args` 都必须被推导。（好吧，`Args` 其实是形参包（parameter pack），而不是类型形参，但就本处讨论而言，我们可以把它当作类型形参来对待。）

`emplace_back` 的类型形参名叫 `Args`，却仍然是万能引用，这一事实强化了我先前的说法：万能引用的*形式*必须是「`T&&`」。并没有要求你必须使用 `T` 这个名字。例如，下面的模板接受一个万能引用，因为形式（「`type&&`」）正确，而且 `param` 的类型将被推导（同样，排除调用者显式指定类型的边角情形）：

```cpp
template<typename MyTemplateType>           // param 是一个
void someFunc(MyTemplateType&& param);      // 万能引用
```

我前面提到，`auto` 变量也可以是万能引用。更准确地说，用 `auto&&` 声明的变量是万能引用，因为类型推导会发生，而且它们具有正确的形式（「`T&&`」）。`auto` 万能引用不像用于函数模板形参的万能引用那样常见，但在 C++11 中它们确实不时出现。到了 C++14，它们出现得多得多，因为 C++14 的 lambda 表达式可以声明 `auto&&` 形参。例如，如果你想写一个 C++14 lambda 来记录任意函数调用所花的时间，可以这样做：

```cpp
auto timeFuncInvocation =
[](auto&& func, auto&&... params)                   // C++14
{
    start timer;
    std::forward<decltype(func)>(func)(             // 在 params 上
        std::forward<decltype(params)>(params)...   // 调用 func
    );
    stop timer and record elapsed time;
};
```

如果你对 lambda 里那段「`std::forward<decltype(某某某)>`」代码的反应是「啥……?!」，那大概只说明你还没读条款 33。别担心。本条重要的是 lambda 声明的那些 `auto&&` 形参。`func` 是一个万能引用，可以绑定到任何可调用对象，无论左值还是右值。`args` 是零个或多个万能引用（即一个万能引用形参包），可以绑定到任意数量的、类型任意的对象。多亏了 `auto` 万能引用，结果是 `timeFuncInvocation` 几乎可以给任何函数执行计时。（关于「任何」与「几乎任何」之间的区别，请翻到条款 30。）

请记住，这整个条款——万能引用的基础——是一个谎言……呃，一种「抽象」。其背后的真相叫做引用折叠（reference collapsing），条款 28 专门讨论这个话题。但真相并不会使这个抽象变得不那么有用。区分右值引用与万能引用，能帮你更准确地阅读源码（「我看到的这个 `T&&` 是只绑定右值，还是什么都绑？」），也能在与同事交流时避免歧义（「我这里用的是万能引用，不是右值引用……」）。它还能让你读懂条款 25 和条款 26，那两条依赖这一区分。所以，拥抱这个抽象吧。沉醉其中吧。正如牛顿的运动定律（严格说来并不正确）通常与爱因斯坦的广义相对论（「真相」）一样有用、而且更易应用，万能引用这一概念通常也比钻研引用折叠的细节更可取。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 如果函数模板形参的类型是 `T&&`，其中 `T` 是被推导的类型，或者某个对象用 `auto&&` 声明，那么该形参或对象就是万能引用。
    - 如果类型声明的形式不恰好是 `type&&`，或者没有发生类型推导，那么 `type&&` 表示右值引用。
    - 万能引用若用右值初始化，就对应右值引用；若用左值初始化，就对应左值引用。

[^1]: 条款 25 解释说，几乎总是应当对万能引用施加 `std::forward`；而本书付印之际，C++ 社群中已有一些人开始把万能引用称为转发引用（forwarding reference）。
