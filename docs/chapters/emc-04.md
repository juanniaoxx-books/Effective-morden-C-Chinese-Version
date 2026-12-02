# 条款 4　掌握查看推导类型的方法 {#emc-04}

<div class="chap-en">卷二《Effective Modern C++》 · 第 1 章 类型推导 · Item 4</div>
<div class="chap-meta"><span>约 2224 字</span><span>阅读约 5 分钟</span><span>16 个代码块</span></div>

!!! abstract "本条要点"
    类型推导的结果看不见摸不着，但你可以用三种手段把它揪出来：IDE 编辑器的悬停提示、编译器的错误信息、以及运行期的输出。前两者各有局限，`std::type_info::name` 甚至按规范就必须给出不准确的结果，IDE 显示的类型也可能晦涩难读。最可靠的做法是用 Boost.TypeIndex 库，但归根结底，任何工具都不能替代对类型推导规则本身的理解。

选择哪种工具来查看类型推导（type deduction）的结果，取决于你希望在软件开发过程的哪个阶段获得这些信息。我们将探讨三种可能：在编辑代码时获得类型推导信息，在编译期获得，以及在运行期获得。

## IDE 编辑器 {#s1}

IDE 中的代码编辑器通常会在你把光标悬停到某个程序实体（如变量、形参、函数等）上时，显示该实体的类型。例如，对于下面这段代码，

```cpp
const int theAnswer = 42;

auto x = theAnswer;
auto y = &theAnswer;
```

IDE 编辑器多半会显示 `x` 的推导类型是 `int`，而 `y` 的是 `const int*`。

要让这一功能生效，你的代码必须处于大致可编译的状态，因为 IDE 之所以能提供这类信息，靠的是运行在 IDE 内部的一个 C++ 编译器（至少是它的前端）。如果这个编译器无法充分理解你的代码、无法解析它并执行类型推导，它就无法告诉你它推导出了什么类型。

对于像 `int` 这样的简单类型，来自 IDE 的信息通常够用。然而我们很快就会看到，当涉及更复杂的类型时，IDE 显示的信息可能并不特别有帮助。让编译器把它推导出的类型显示出来，一个有效的办法就是以一种导致编译错误的方式使用该类型。报告该错误的错误信息几乎肯定会提到造成问题的那个类型。

例如，假设我们想看看上一个例子中为 `x` 和 `y` 推导出的类型。我们先声明一个只有声明、没有定义的类模板。像下面这样就很好：

```cpp
template<typename T> // 只声明 TD，
class TD;            // TD == "Type Displayer"
```

试图实例化这个模板会引发一条错误信息，因为没有可供实例化的模板定义。要看到 `x` 和 `y` 的类型，只需用它们的类型去实例化 TD：

```cpp
TD<decltype(x)> xType; // 诱发错误信息，
TD<decltype(y)> yType; // 其中包含 x 和 y 的类型
```

我采用的变量名形式是「变量名 + `Type`」，因为这类名字产生的错误信息往往能帮我找到自己需要的信息。对于上面的代码，我的编译器之一给出的诊断信息部分如下（我们想要的类型信息已在下面标出）：

```cpp
error: aggregate 'TD<int> xType' has incomplete type and
cannot be defined
error: aggregate 'TD<const int *> yType' has incomplete type
and cannot be defined
```

另一个编译器提供同样的信息，但形式不同：

```cpp
error: 'xType' uses undefined class 'TD<int>'
error: 'yType' uses undefined class 'TD<const int *>'
```

除格式差异之外，我测试过的所有编译器在使用这一技巧时，都会产生带有有用类型信息的错误信息。

## 运行期输出 {#s2}

用 `printf` 来显示类型信息的做法（我并不是在建议你使用 `printf`）要到运行期才能用，但它让你能完全控制输出的格式。难点在于为你所关心的类型创建一种适合显示的文本表示。「小菜一碟，」你想，「有 `typeid` 和 `std::type_info::name` 来救场。」在我们继续探寻为 `x` 和 `y` 推导出的类型的过程中，你可能会想到可以这样写：

```cpp
std::cout << typeid(x).name() << '\n'; // 显示
std::cout << typeid(y).name() << '\n'; // x 和 y 的类型
```

这种做法依赖于这样一个事实：对 `x` 或 `y` 这样的对象调用 `typeid` 会得到一个 `std::type_info` 对象，而 `std::type_info` 有一个成员函数 `name`，它产生该类型名字的 C 风格字符串（即 `const char*`）表示。

调用 `std::type_info::name` 并不保证返回任何有意义的东西，但各实现都尽量提供帮助。帮助的程度参差不齐。例如，GNU 和 Clang 编译器报告 `x` 的类型是 "`i`"，`y` 的类型是 "`PKi`"。一旦你了解到在这两个编译器的输出中，"`i`" 表示 "`int`"，"`PK`" 表示 "pointer to `const`"（指向 `const` 的指针），这些结果就说得通了。（这两个编译器都支持一个工具 `c++filt`，用来解码这类「经过名修饰（mangled）」的类型名。）微软的编译器产生的输出不那么晦涩：`x` 是 "`int`"，`y` 是 "`int const *`"。

因为这些结果对于 `x` 和 `y` 的类型来说是正确的，你可能忍不住认为类型报告的问题已经解决了，但先别急。考虑一个更复杂的例子：

```cpp
template<typename T>             // 要被调用的
void f(const T& param);          // 模板函数

std::vector<Widget> createVec(); // 工厂函数
const auto vw = createVec();     // 用工厂返回值初始化 vw

if (!vw.empty()) {
    f(&vw[0]);                   // 调用 f
    …
}
```

这段代码涉及一个用户自定义类型（`Widget`）、一个 STL 容器（`std::vector`）和一个 `auto` 变量（`vw`），它更能代表你可能希望对编译器推导出的类型有所了解的情形。例如，如果能知道 `f` 中的模板类型形参 `T` 和函数形参 `param` 被推导成什么类型，那会很有用。

对这个问题动用 `typeid` 很直接。只需在 `f` 里加些代码，把你想看的类型显示出来：

```cpp
template<typename T>
void f(const T& param)
{
    using std::cout;
    cout << "T = " << typeid(T).name() << '\n';         // 显示 T
    cout << "param = " << typeid(param).name() << '\n'; // 显示
    …                                                   // param 的
}                                                       // 类型
```

由 GNU 和 Clang 编译器生成的可执行文件产生这样的输出：

```cpp
T = PK6Widget
param = PK6Widget
```

我们已经知道，对这些编译器而言，`PK` 的意思是「指向 `const` 的指针」，那么唯一的谜团就是数字 `6`。它不过是后面那个类名（`Widget`）的字符数。所以这些编译器告诉我们，`T` 和 `param` 的类型都是 `const Widget*`。

微软的编译器与之一致：

```cpp
T = class Widget const *
param = class Widget const *
```

三个彼此独立的编译器产生同样的信息，这暗示该信息是准确的。但再仔细看看。在模板 `f` 中，`param` 的声明类型是 `const T&`。既然如此，`T` 和 `param` 具有相同的类型，岂不显得有些奇怪？例如，如果 `T` 是 `int`，`param` 的类型就应该是 `const int&`——根本不是同一个类型。

遗憾的是，`std::type_info::name` 的结果并不可靠。例如在本例中，三个编译器为 `param` 报告的类型都是不正确的。而且，它们本质上必然不正确，因为 `std::type_info::name` 的规范要求把该类型当作以按值形参（by-value parameter）传给模板函数那样来对待。正如条款 1 所解释的，这意味着：如果该类型是引用，其引用性（reference-ness）会被忽略；而去掉引用后的类型如果是 `const`（或 `volatile`），其 const 性（或 volatile 性）也会被忽略。这就是为什么 `param` 的类型——它是 `const Widget* const&`——被报告为 `const Widget*`：先去掉类型的引用性，再消除所得指针的 const 性。

同样遗憾的是，IDE 编辑器显示的类型信息也不可靠——至少不能说可靠地有用。对同一个例子，我所知道的一个 IDE 编辑器把 `T` 的类型报告为（我没有编造）：

```cpp
const
std::_Simple_types<std::_Wrap_alloc<std::_Vec_base_types<Widget,
std::allocator<Widget> >::_Alloc>::value_type>::value_type *
```

同一个 IDE 编辑器把 `param` 的类型显示为：

```cpp
const std::_Simple_types<...>::value_type *const &
```

这比 `T` 的类型要不吓人一些，但中间那个「`...`」令人困惑，直到你意识到这是该 IDE 编辑器的说法：「我把属于 `T` 类型的那些东西都省略了。」运气好的话，你的开发环境处理这类代码会做得更好。

如果你更倾向于依赖库而不是运气，那么你会乐于知道：在 `std::type_info::name` 和 IDE 可能失败的地方，Boost TypeIndex 库（常写作 Boost.TypeIndex）被设计成能够成功。该库并不是标准 C++ 的一部分，但 IDE 和 `TD` 这样的模板也不是。此外，Boost 库（可在 boost.com 获得）是跨平台的、开源的，并且其许可证设计得连最多疑的公司法务团队都能接受，这意味着使用 Boost 库的代码几乎和依赖标准库的代码一样可移植。

下面是我们的函数 `f` 如何用 Boost.TypeIndex 产生准确的类型信息：

```cpp
#include <boost/type_index.hpp>

template<typename T>
void f(const T& param)
{
    using std::cout;
    using boost::typeindex::type_id_with_cvr;

    // 显示 T
    cout << "T = "
         << type_id_with_cvr<T>().pretty_name()
         << '\n';

    // 显示 param 的类型
    cout << "param = "
         << type_id_with_cvr<decltype(param)>().pretty_name()
         << '\n';
    …
}
```

其工作方式是：函数模板 `boost::typeindex::type_id_with_cvr` 接受一个类型实参（即我们想了解信息的那个类型），并且不去除 `const`、`volatile` 或引用修饰符（模板名中的「`with_cvr`」即由此而来）。结果是一个 `boost::typeindex::type_index` 对象，它的 `pretty_name` 成员函数产生一个 `std::string`，其中包含该类型的人类友好表示。对于这个 `f` 的实现，再考虑一下使用 `typeid` 时会为 `param` 产生不正确类型信息的那个调用：

```cpp
std::vector<Widget> createVec(); // 工厂函数
const auto vw = createVec();     // 用工厂返回值初始化 vw

if (!vw.empty()) {
    f(&vw[0]);                   // 调用 f
    …
}
```

在 GNU 和 Clang 的编译器下，Boost.TypeIndex 产生这样的（准确）输出：

```cpp
T = Widget const*
param = Widget const* const&
```

在微软的编译器下的结果基本相同：

```cpp
T = class Widget const *
param = class Widget const * const &
```

这种近乎一致当然很好，但重要的是要记住：IDE 编辑器、编译器错误信息和 Boost.TypeIndex 这类库，都只是你可以用来帮助自己弄清编译器推导出什么类型的工具。它们都可能有用，但归根结底，对条款 1–3 中类型推导信息的理解是无法替代的。

## 要点回顾 {#s3}

!!! tip "要点回顾"
    - 推导类型（deduced type）常常可以用 IDE 编辑器、编译器错误信息和 Boost TypeIndex 库看到。
    - 某些工具的结果可能既没有帮助也不准确，因此理解 C++ 的类型推导规则仍然必不可少。
