# 条款 22　使用 Pimpl 惯用法时，在实现文件中定义特殊成员函数 {#emc-22}

<div class="chap-en">卷二《Effective Modern C++》 · 第 4 章 智能指针 · Item 22</div>
<div class="chap-meta"><span>约 3277 字</span><span>阅读约 8 分钟</span><span>16 个代码块</span></div>

!!! abstract "本条要点"
    用 `std::unique_ptr` 实现的 Pimpl 惯用法有个隐蔽的陷阱：编译器为类隐式生成的析构函数和移动操作，会在 `Widget::Impl` 尚未定义的地方实例化 `std::unique_ptr` 的删除器，从而对不完整类型施用 `delete`。解决办法是在头文件里声明析构函数与移动操作，在实现文件里、`Widget::Impl` 已定义之后再给出定义，哪怕函数体就是 `= default`。拷贝操作也必须自己写，因为 `std::unique_ptr` 只可移动，且编译器生成的拷贝只会浅拷贝指针本身。这套建议只适用于 `std::unique_ptr`；换成 `std::shared_ptr` 时，删除器类型不进入智能指针的类型，因而不必如此周折。

如果你曾经不得不与过长的构建时间作斗争，那么你对 Pimpl 惯用法（Pimpl Idiom，「pointer to implementation」，指针指向实现）一定不陌生。这种技术的做法是：用一个指向实现类（或结构体）的指针替换类的数据成员，把原本位于主类中的数据成员放进实现类，再通过该指针间接访问这些数据成员。例如，假设 `Widget` 是这样：

```cpp
class Widget {                      // 位于头文件 "widget.h" 中
public:
    Widget();
    …
private:
    std::string name;
    std::vector<double> data;
    Gadget g1, g2, g3;              // Gadget 是某个用户定义的类型
};
```

由于 `Widget` 的数据成员是 `std::string`、`std::vector` 和 `Gadget` 类型的，要让 `Widget` 通过编译，这些类型对应的头文件就必须在场，而这意味着 `Widget` 的客户端必须 `#include <string>`、`<vector>` 和 `gadget.h`。这些头文件增加了 `Widget` 客户端的编译时间，并且让这些客户端依赖于头文件的内容。头文件内容一变，`Widget` 的客户端就必须重新编译。标准头文件 `<string>` 和 `<vector>` 不常改动，但 `gadget.h` 却可能频繁修订。

在 C++98 中应用 Pimpl 惯用法，可以让 `Widget` 用一个指向「已声明但未定义」的结构体的裸指针来替换它的数据成员：

```cpp
class Widget {                      // 仍在头文件 "widget.h" 中
public:
    Widget();
    ~Widget();                      // 需要析构函数——原因见下
    …
private:
    struct Impl;                    // 声明实现结构体
    Impl *pImpl;                    // 以及指向它的指针
};
```

由于 `Widget` 不再提及 `std::string`、`std::vector` 和 `Gadget` 这些类型，`Widget` 的客户端也不再需要 `#include` 这些类型对应的头文件。这加快了编译速度，同时也意味着，即使这些头文件里有什么东西变了，`Widget` 的客户端也不受影响。

一个已经声明、但尚未定义的类型称为不完整类型（incomplete type）。`Widget::Impl` 就是这样的类型。对不完整类型能做的事情很少，但声明一个指向它的指针就是其中之一。Pimpl 惯用法正是利用了这一点。Pimpl 惯用法的第一部分，是声明一个「指向不完整类型的指针」形式的数据成员；第二部分，是对那个持有「原先位于原类中的数据成员」的对象进行动态分配与释放。分配和释放的代码放在实现文件里，例如对 `Widget` 而言就是 `widget.cpp`：

```cpp
#include "widget.h"                 // 位于实现文件 "widget.cpp" 中
#include "gadget.h"
#include <string>
#include <vector>

struct Widget::Impl {               // Widget::Impl 的定义
    std::string name;               // 其数据成员原先位于
    std::vector<double> data;       // Widget 之中
    Gadget g1, g2, g3;
};

Widget::Widget()                    // 为这个 Widget 对象
: pImpl(new Impl)                   // 分配数据成员
{}

Widget::~Widget()                   // 销毁这个对象的
{ delete pImpl; }                   // 数据成员
```

这里我特意写出 `#include` 指令，是为了说明对 `std::string`、`std::vector` 和 `Gadget` 头文件的整体依赖依然存在。只不过这些依赖从 `widget.h`（对 `Widget` 的客户端可见并被它们使用）转移到了 `widget.cpp`（只对 `Widget` 的实现者可见并被其使用）。我还标出了动态分配和释放 `Impl` 对象的那些代码。正是「`Widget` 被销毁时必须释放这个对象」这一需求，使得 `Widget` 的析构函数成为必需。

但我给你看的是 C++98 的代码，那东西散发着上一个千年的陈腐气息。它用的是裸指针、裸 `new` 和裸 `delete`，一切都那么……裸。本章的立足点是：智能指针优于裸指针。而如果我们想要的，是在 `Widget` 构造函数里动态分配一个 `Widget::Impl` 对象，并让它与 `Widget` 同时销毁，那么 `std::unique_ptr`（见条款 18）恰恰就是我们需要的工具。把裸的 `pImpl` 指针换成 `std::unique_ptr`，头文件里的代码就变成这样：

```cpp
class Widget {                      // 位于 "widget.h"
public:
    Widget();
    …
private:
    struct Impl;
    std::unique_ptr<Impl> pImpl;    // 使用智能指针
};                                  // 而非裸指针
```

实现文件里的代码则变成这样：

```cpp
#include "widget.h"                 // 位于 "widget.cpp"
#include "gadget.h"
#include <string>
#include <vector>

struct Widget::Impl {               // 同前
    std::string name;
    std::vector<double> data;
    Gadget g1, g2, g3;
};

Widget::Widget()                    // 按条款 21，通过
: pImpl(std::make_unique<Impl>())   // std::make_unique
{}                                  // 创建 std::unique_ptr
```

你会注意到 `Widget` 的析构函数不再出现了。这是因为我们没有任何代码要放进去。`std::unique_ptr` 在它（这个 `std::unique_ptr`）被销毁时会自动删除自己所指向的对象，所以我们不必自己删除任何东西。这正是智能指针的吸引力之一：它们免除了我们亲手进行手工资源释放的必要。

这段代码能够编译，但唉——最微不足道的客户端用法却编译不过：

```cpp
#include "widget.h"

Widget w;                           // 错误！
```

你收到的错误信息取决于所用的编译器，但文字中一般会提到对不完整类型施用 `sizeof` 或 `delete` 之类的内容。这些操作不在「可以对这类类型做的事情」之列。

这种表面上的失败令人警觉，因为 (1) `std::unique_ptr` 号称支持不完整类型，(2) Pimpl 惯用法是 `std::unique_ptr` 最常见的用例之一。幸运的是，让代码工作起来很容易，需要的只是对问题成因的基本理解。

问题出在 `w` 被销毁（例如离开作用域）时生成的那些代码上。那一刻，它的析构函数被调用。在使用 `std::unique_ptr` 的那个类定义中，我们没有声明析构函数，因为我们没有代码要放进去。按照编译器生成特殊成员函数（special member function）的通常规则（见条款 17），编译器会为我们生成一个析构函数。在这个析构函数里，编译器插入代码来调用 `Widget` 的数据成员 `pImpl` 的析构函数。`pImpl` 是一个 `std::unique_ptr<Widget::Impl>`，也就是一个使用默认删除器（default deleter）的 `std::unique_ptr`。默认删除器是一个对 `std::unique_ptr` 内部的裸指针施用 `delete` 的函数。然而，在使用 `delete` 之前，各实现通常会让默认删除器动用 C++11 的 `static_assert`，以确保该裸指针没有指向不完整类型。于是，当编译器为 `Widget w` 的销毁生成代码时，它一般会遇到一个失败的 `static_assert`，而那通常就是错误信息的来源。这条信息之所以与 `w` 被销毁的位置相关联，是因为 `Widget` 的析构函数和所有编译器生成的特殊成员函数一样，是隐式 `inline` 的。信息本身则常常指向 `w` 被创建的那一行，因为正是显式创建该对象的源代码，导致了它后来的隐式销毁。

要解决这个问题，你只需确保：在生成销毁 `std::unique_ptr<Widget::Impl>` 的代码的那一点上，`Widget::Impl` 是完整类型。类型在其定义被看到之后就变为完整，而 `Widget::Impl` 是在 `widget.cpp` 内部定义的。于是，成功编译的关键就在于：让编译器只在 `widget.cpp` 内部、在 `Widget::Impl` 已经定义之后，才看到 `Widget` 析构函数的函数体（也就是编译器将要生成「销毁 `std::unique_ptr` 数据成员」的代码的地方）。

安排这一点很简单。在 `widget.h` 中声明 `Widget` 的析构函数，但不要在那里定义它：

```cpp
class Widget {                      // 同前，位于 "widget.h"
public:
    Widget();
    ~Widget();                      // 只有声明
    …
private:                            // 同前
    struct Impl;
    std::unique_ptr<Impl> pImpl;
};
```

在 `widget.cpp` 中、`Widget::Impl` 定义之后定义它：

```cpp
#include "widget.h"                 // 同前，位于 "widget.cpp"
#include "gadget.h"
#include <string>
#include <vector>

struct Widget::Impl {               // 同前，Widget::Impl
    std::string name;               // 的定义
    std::vector<double> data;
    Gadget g1, g2, g3;
};

Widget::Widget()                    // 同前
: pImpl(std::make_unique<Impl>())
{}

Widget::~Widget()                   // ~Widget 的定义
{}
```

这样效果很好，而且打字最少。但如果你想强调「编译器生成的析构函数本来就会做对的事——我声明它，唯一的原因就是让它的定义在 `Widget` 的实现文件中生成」，也可以用「`=` `default`」来定义析构函数体：

```cpp
Widget::~Widget() = default;        // 与上面的效果相同
```

使用 Pimpl 惯用法的类是移动支持的天然候选，因为编译器生成的移动操作所做的正是我们想要的：对底层的 `std::unique_ptr` 执行移动。正如条款 17 所解释的，在 `Widget` 中声明析构函数会阻止编译器生成移动操作，所以如果你想要移动支持，就必须自己声明这些函数。既然编译器生成的版本行为本来就正确，你很可能会想这样实现它们：

```cpp
class Widget {                      // 仍在
public:                             // "widget.h" 中
    Widget();
    ~Widget();
    Widget(Widget&& rhs) = default;             // 想法对，
    Widget& operator=(Widget&& rhs) = default;  // 代码错！
    …
private:                            // 同前
    struct Impl;
    std::unique_ptr<Impl> pImpl;
};
```

这种做法会导致与「声明类时不带析构函数」同类的问题，而且根本原因相同。编译器生成的移动赋值运算符需要先销毁 `pImpl` 所指向的对象，然后再重新赋值，但在 `Widget` 的头文件中，`pImpl` 指向的是不完整类型。移动构造函数的情形则不同：那里的问题在于，编译器通常会生成「一旦移动构造函数内部出现异常就销毁 `pImpl`」的代码，而销毁 `pImpl` 要求 `Impl` 是完整类型。

因为问题与之前相同，所以修复方式也相同——把移动操作的定义移入实现文件：

```cpp
class Widget {                      // 仍在 "widget.h" 中
public:
    Widget();
    ~Widget();
    Widget(Widget&& rhs);           // 只有
    Widget& operator=(Widget&& rhs); // 声明
    …
private:                            // 同前
    struct Impl;
    std::unique_ptr<Impl> pImpl;
};
```

```cpp
#include "widget.h"                 // 同前，
…                                   // 位于 "widget.cpp"
struct Widget::Impl { … };          // 同前

Widget::Widget()                    // 同前
: pImpl(std::make_unique<Impl>())
{}

Widget::~Widget() = default;                        // 同前
Widget::Widget(Widget&& rhs) = default;             // 定义
Widget& Widget::operator=(Widget&& rhs) = default;
```

Pimpl 惯用法是一种减少类的实现与类的客户端之间编译依赖的手段，但从概念上说，使用这个惯用法并不改变类所代表的东西。原来的 `Widget` 类含有 `std::string`、`std::vector` 和 `Gadget` 数据成员，而假定 `Gadget` 与 `std::string`、`std::vector` 一样可以拷贝，那么 `Widget` 支持拷贝操作就是合情合理的。这些函数我们必须自己写，因为 (1) 编译器不会为带有 `std::unique_ptr` 这类只可移动（move-only）类型的类生成拷贝操作，(2) 即使生成了，生成的函数也只会拷贝 `std::unique_ptr`（也就是做浅拷贝（shallow copy）），而我们想要拷贝的是指针所指的东西（也就是做深拷贝（deep copy））。

按如今已经很熟悉的套路，我们在头文件中声明这些函数，在实现文件中实现它们：

```cpp
class Widget {                      // 仍在 "widget.h" 中
public:
    …                               // 其他函数，同前
    Widget(const Widget& rhs);      // 只有
    Widget& operator=(const Widget& rhs); // 声明
private:                            // 同前
    struct Impl;
    std::unique_ptr<Impl> pImpl;
};
```

```cpp
#include "widget.h"                 // 同前，
…                                   // 位于 "widget.cpp"
struct Widget::Impl { … };          // 同前
Widget::~Widget() = default;        // 其他函数，同前

Widget::Widget(const Widget& rhs)   // 拷贝构造函数
: pImpl(std::make_unique<Impl>(*rhs.pImpl))
{}

Widget& Widget::operator=(const Widget& rhs)    // 拷贝赋值运算符
{
    *pImpl = *rhs.pImpl;
    return *this;
}
```

两个函数的实现都很常规。每一种情形下，我们都只是把 `Impl` 结构体的各个字段从源对象（`rhs`）拷贝到目标对象（`*this`）。与其逐字段拷贝，我们利用了这样一个事实：编译器会为 `Impl` 创建拷贝操作，而这些操作会自动拷贝每个字段。于是，我们通过调用 `Widget::Impl` 的编译器生成拷贝操作，来实现 `Widget` 的拷贝操作。在拷贝构造函数里，注意我们仍然遵循条款 21 的建议，优先使用 `std::make_unique` 而不是直接使用 `new`。就实现 Pimpl 惯用法而言，`std::unique_ptr` 是应当使用的智能指针，因为对象内部（例如 `Widget` 内部）的 `pImpl` 指针，对相应的实现对象（例如那个 `Widget::Impl` 对象）拥有独占所有权（exclusive ownership）。不过，有意思的是，如果我们改用 `std::shared_ptr` 而不是 `std::unique_ptr` 作为 `pImpl`，就会发现本条的建议不再适用。那时无需在 `Widget` 中声明析构函数，而没有用户声明的析构函数，编译器就会欣然生成移动操作，而这些操作的行为恰恰正是我们所要的。也就是说，给定下面这段位于 `widget.h` 中的代码，

```cpp
class Widget {                      // 位于 "widget.h"
public:
    Widget();
    …                               // 没有析构函数的声明，
                                    // 也没有移动操作的声明
private:
    struct Impl;
    std::shared_ptr<Impl> pImpl;    // 用 std::shared_ptr
};                                  // 而非 std::unique_ptr
```

以及下面这段 `#include` 了 `widget.h` 的客户端代码，

```cpp
Widget w1;
auto w2(std::move(w1));             // 移动构造 w2
w1 = std::move(w2);                 // 移动赋值给 w1
```

一切都会如我们所愿地编译并运行：`w1` 会被默认构造，它的值被移动到 `w2`，那个值又被移回 `w1`，然后 `w1` 和 `w2` 都被销毁（从而使所指的 `Widget::Impl` 对象被销毁）。

`std::unique_ptr` 与 `std::shared_ptr` 在充当 `pImpl` 指针时行为不同，根源在于它们支持自定义删除器（custom deleter）的方式不同。对 `std::unique_ptr` 而言，删除器的类型是智能指针类型的一部分，这使得编译器可以生成更小的运行期数据结构和更快的运行期代码。这种更高效率的一个后果是：当使用编译器生成的特殊函数（例如析构函数或移动操作）时，所指的类型必须是完整的。对 `std::shared_ptr` 而言，删除器的类型不是智能指针类型的一部分。这必然带来更大的运行期数据结构和稍慢的代码，但在使用编译器生成的特殊函数时，所指的类型不必是完整的。就 Pimpl 惯用法而言，在 `std::unique_ptr` 与 `std::shared_ptr` 的特性之间其实并不存在真正的取舍，因为像 `Widget` 与 `Widget::Impl` 这样的类之间的关系是独占所有权，这就使得 `std::unique_ptr` 成为这项工作的恰当工具。尽管如此，还是值得知道：在存在共享所有权（shared ownership）的场合（以及其他场合——那些 `std::shared_ptr` 因此成为合适设计选择的场合），没有必要像使用 `std::unique_ptr` 时那样，绕着「必须在实现文件中定义特殊成员函数」这道弯子走。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - Pimpl 惯用法通过减少类的客户端与类的实现之间的编译依赖来缩短构建时间。
    - 对于 `std::unique_ptr` 形式的 `pImpl` 指针，要在类的头文件中声明特殊成员函数，但在实现文件中实现它们。即便默认的函数实现已经可用，也要这样做。
    - 上述建议适用于 `std::unique_ptr`，不适用于 `std::shared_ptr`。
