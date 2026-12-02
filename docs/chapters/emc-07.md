# 条款 7　创建对象时区分 () 与 {} {#emc-07}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 7</div>
<div class="chap-meta"><span>约 3819 字</span><span>阅读约 9 分钟</span><span>23 个代码块</span></div>

!!! abstract "本条要点"
    C++11 允许用小括号、等号或花括号来指定初始值，其中花括号初始化适用的场合最广，能阻止窄化转换，也不受 C++ 最令人头疼的解析之害。但花括号初始化与 `std::initializer_list` 形参、构造函数重载决议之间关系错综，代码的实际行为常常出人意料。作者的建议是：作为类的作者，应设计构造函数，使得调用的重载不受调用者使用小括号还是花括号的影响；作为类的使用者，则选定一种分隔符并始终如一地使用。

看你从哪个角度看，C++11 中对象初始化的语法选择，要么体现了令人眼花缭乱的丰富，要么就是一团令人困惑的乱麻。一般规则是，初始值可以用小括号、等号或花括号来指定：

```cpp
int x(0);                 // 初始值在小括号里
int y = 0;                // 初始值跟在 "=" 之后
int z{ 0 };               // 初始值在花括号里
```

很多情况下，等号还可以和花括号一起使用：

```cpp
int z = { 0 };            // 初始值同时用了 "=" 和花括号
```

在本条款余下的部分，我一般会忽略「等号加花括号」这种语法，因为 C++ 通常把它与只用花括号的写法同等看待。「困惑的乱麻」派指出，用等号做初始化常常误导 C++ 新手，让他们以为正在发生赋值，其实并没有。对于 `int` 这样的内建类型，这点区别只是纸面上的；但对于用户定义类型，区分初始化和赋值就很重要了，因为二者涉及的是不同的函数调用：

```cpp
Widget w1;                // 调用默认构造函数
Widget w2 = w1;           // 不是赋值，调用拷贝构造函数
w1 = w2;                  // 是赋值，调用拷贝赋值运算符 operator=
```

即便有若干种初始化语法，C++98 仍有些场合无法表达想要的初始化。例如，没有办法直接指明一个 STL 容器应该持有某一组特定的值（比如 1、3 和 5）。

为化解多种初始化语法造成的混乱，同时也因为这些语法并未覆盖所有初始化场景，C++11 引入了统一初始化（uniform initialization）：一种单一的初始化语法，至少在概念上可以在任何地方使用，并能表达一切。它建立在花括号之上，因此我更喜欢称之为花括号初始化（braced initialization）。「统一初始化」是一种理念，「花括号初始化」是一种语法构造。

花括号初始化让你能够表达从前无法表达的东西。用花括号指定容器的初始内容十分容易：

```cpp
std::vector<int> v{ 1, 3, 5 };   // v 的初始内容是 1, 3, 5
```

花括号还可以用来为非静态数据成员指定默认初始值。这项 C++11 新增的能力与「`=`」初始化语法共享，但小括号不具备：

```cpp
class Widget {
    …
private:
    int x{ 0 };           // 没问题，x 的默认值是 0
    int y = 0;            // 也没问题
    int z(0);             // 错误！
};
```

另一方面，不可拷贝的对象（例如 `std::atomic`，见条款 40）可以用花括号或小括号初始化，但不能用「`=`」：

```cpp
std::atomic<int> ai1{ 0 };       // 没问题
std::atomic<int> ai2(0);         // 没问题
std::atomic<int> ai3 = 0;        // 错误！
```

这样就很容易理解，为什么花括号初始化被称为「统一」的。在 C++ 指定初始化表达式的三种方式中，只有花括号可以在所有场合使用。

花括号初始化的一项新奇之处，是它禁止内建类型之间的隐式窄化转换（narrowing conversion）。如果花括号初始化器里某个表达式的值不能保证由被初始化对象的类型表示出来，这段代码就编译不过：

```cpp
double x, y, z;
…
int sum1{ x + y + z };    // 错误！double 之和
                          // 未必能由 int 表示
```

用小括号和「`=`」的初始化并不检查窄化转换，因为那会破坏太多既有代码：

```cpp
int sum2(x + y + z);      // 可以（表达式的值被截断为 int）
int sum3 = x + y + z;     // 同上
```

花括号初始化另一个值得注意的特征，是它对 C++ 最令人头疼的解析（most vexing parse）免疫。C++ 有一条规则：凡是可以解析为声明的东西，就必须按声明来解释。这条规则的一个副作用就是最令人头疼的解析，它最常困扰开发者的情形是：本想默认构造一个对象，却一不留神声明了一个函数。问题的根源在于，如果你想带一个实参调用构造函数，可以这样写：

```cpp
Widget w1(10);            // 用实参 10 调用 Widget 构造函数
```

但如果你用类似的语法去调用不带实参的 `Widget` 构造函数，你声明的就是一个函数而不是对象：

```cpp
Widget w2();              // 最令人头疼的解析！声明了一个
                          // 名为 w2、返回 Widget 的函数！
```

函数形参列表不能用花括号声明，所以用花括号默认构造对象不会有这个问题：

```cpp
Widget w3{};              // 不带实参调用 Widget 构造函数
```

如此看来，花括号初始化值得称道之处颇多。它是可用于场合最广的语法，它能阻止隐式窄化转换，它对 C++ 最令人头疼的解析免疫。三项好处齐备！那么，为什么本条款不命名为「优先选用花括号初始化语法」之类呢？

花括号初始化的缺点，是它伴随的某些行为常常出人意料。这些行为源自花括号初始化器、`std::initializer_list` 与构造函数重载决议之间异常纠缠的关系。它们的相互作用会导致代码看起来该做一件事，实际却在做另一件事。例如，条款 2 解释了：当 `auto` 声明的变量带花括号初始化器时，推导出的类型是 `std::initializer_list`，尽管用同样的初始化器以其他方式声明变量会得到更符合直觉的类型。因此，你越是喜欢 `auto`，就越不会对花括号初始化热情高涨。

在构造函数调用中，只要不涉及 `std::initializer_list` 形参，小括号和花括号的含义相同：

```cpp
class Widget {
public:
    Widget(int i, bool b);       // 构造函数未声明
    Widget(int i, double d);     // std::initializer_list 形参
    …
};
Widget w1(10, true);             // 调用第一个构造函数
Widget w2{10, true};             // 也调用第一个构造函数
Widget w3(10, 5.0);              // 调用第二个构造函数
Widget w4{10, 5.0};              // 也调用第二个构造函数
```

然而，只要有一个或多个构造函数声明了 `std::initializer_list` 类型的形参，使用花括号初始化语法的调用就会**强烈**偏好接受 `std::initializer_list` 的重载。强烈。只要编译器有**任何办法**把使用花括号初始化器的调用解释为调用接受 `std::initializer_list` 的构造函数，编译器就会采用这种解释。例如，如果给上面的 `Widget` 类增加一个接受 `std::initializer_list<long double>` 的构造函数：

```cpp
class Widget {
public:
    Widget(int i, bool b);                            // 同前
    Widget(int i, double d);                          // 同前
    Widget(std::initializer_list<long double> il);    // 新增
    …
};
```

那么 `Widget` 的 `w2` 和 `w4` 就会用这个新构造函数来构造，尽管 `std::initializer_list` 的元素类型（`long double`）与那些非 `std::initializer_list` 构造函数相比，对两个实参的匹配都更差！看看：

```cpp
Widget w1(10, true);      // 用小括号，同前，
                          // 调用第一个构造函数
Widget w2{10, true};      // 用花括号，但现在调用
                          // std::initializer_list 构造函数
                          // （10 和 true 转换为 long double）
Widget w3(10, 5.0);       // 用小括号，同前，
                          // 调用第二个构造函数
Widget w4{10, 5.0};       // 用花括号，但现在调用
                          // std::initializer_list 构造函数
                          // （10 和 5.0 转换为 long double）
```

甚至连通常的拷贝构造和移动构造，也可能被 `std::initializer_list` 构造函数劫持：

```cpp
class Widget {
public:
    Widget(int i, bool b);                            // 同前
    Widget(int i, double d);                          // 同前
    Widget(std::initializer_list<long double> il);    // 同前
    operator float() const;                           // 转换为
    …                                                 // float
};
Widget w5(w4);              // 用小括号，调用拷贝构造函数
Widget w6{w4};              // 用花括号，调用
                            // std::initializer_list 构造函数
                            // （w4 转换为 float，
                            // float 再转换为 long double）
Widget w7(std::move(w4));   // 用小括号，调用移动构造函数
Widget w8{std::move(w4)};   // 用花括号，调用
                            // std::initializer_list 构造函数
                            // （原因同 w6）
```

编译器把花括号初始化器与接受 `std::initializer_list` 的构造函数匹配的决心如此之强，以至于即使最匹配的 `std::initializer_list` 构造函数无法调用，它依然会胜出。例如：

```cpp
class Widget {
public:
    Widget(int i, bool b);                        // 同前
    Widget(int i, double d);                      // 同前
    Widget(std::initializer_list<bool> il);       // 元素类型
                                                  // 现在是 bool
    …                                             // 没有隐式
};                                                // 转换函数
Widget w{10, 5.0};          // 错误！需要窄化转换
```

这里，编译器会忽略前两个构造函数（其中第二个对两个实参类型都是精确匹配），而去尝试调用接受 `std::initializer_list<bool>` 的构造函数。调用那个构造函数需要把 `int`（`10`）和 `double`（`5.0`）转换为 `bool`。两次转换都是窄化转换（`bool` 无法精确表示这两个值中的任何一个），而花括号初始化器内部禁止窄化转换，所以这次调用不合法，代码被拒绝。

只有当花括号初始化器中的实参类型无论如何都无法转换为 `std::initializer_list` 中的类型时，编译器才会退回到常规的重载决议。例如，如果我们把 `std::initializer_list<bool>` 构造函数换成接受 `std::initializer_list<std::string>` 的版本，那些非 `std::initializer_list` 构造函数又重新成为候选，因为 `int` 和 `bool` 根本无法转换为 `std::string`：

```cpp
class Widget {
public:
    Widget(int i, bool b);                            // 同前
    Widget(int i, double d);                          // 同前
    // std::initializer_list 的元素类型现在是 std::string
    Widget(std::initializer_list<std::string> il);
    …                                                 // 没有隐式
};                                                    // 转换函数
Widget w1(10, true);      // 用小括号，仍然调用第一个构造函数
Widget w2{10, true};      // 用花括号，现在调用第一个构造函数
Widget w3(10, 5.0);       // 用小括号，仍然调用第二个构造函数
Widget w4{10, 5.0};       // 用花括号，现在调用第二个构造函数
```

至此，我们对花括号初始化器与构造函数重载的考察接近尾声，但还有一个有趣的边界情形需要交代。假设你用一对空花括号来构造一个既支持默认构造、又支持 `std::initializer_list` 构造的对象。这对空花括号是什么意思？如果它表示「没有实参」，你得到的是默认构造；如果它表示「空的 `std::initializer_list`」，你得到的是用不含元素的 `std::initializer_list` 进行的构造。

规则是：你得到默认构造。空花括号意味着没有实参，而不是一个空的 `std::initializer_list`：

```cpp
class Widget {
public:
    Widget();                                     // 默认构造函数
    Widget(std::initializer_list<int> il);        // std::initializer
                                                  // _list 构造函数
    …                                             // 没有隐式
};                                                // 转换函数
Widget w1;                 // 调用默认构造函数
Widget w2{};               // 也调用默认构造函数
Widget w3();               // 最令人头疼的解析！声明了一个函数！
```

如果你想用一个空的 `std::initializer_list` 调用 `std::initializer_list` 构造函数，办法是把这对空花括号变成构造函数的实参——把空花括号放进标明你所传递内容的小括号或花括号里面：

```cpp
Widget w4({});             // 用空列表调用
                           // std::initializer_list 构造函数
Widget w5{{}};             // 同上
```

至此，关于花括号初始化器、`std::initializer_list` 和构造函数重载的这一套看似晦涩的规则在你脑子里翻腾，你也许在想，这些信息在日常编程中究竟有多重要。比你想象的更重要，因为直接受影响的类中就有 `std::vector`。`std::vector` 有一个非 `std::initializer_list` 构造函数，允许你指定容器的初始大小以及每个初始元素应有的值；但它还有一个接受 `std::initializer_list` 的构造函数，允许你指定容器中的初始值。如果你创建一个元素为数值类型的 `std::vector`（例如 `std::vector<int>`），并向构造函数传递两个实参，那么这两个实参是用小括号还是用花括号括起来，结果会有天壤之别：

```cpp
std::vector<int> v1(10, 20);   // 使用非 std::initializer_list
                               // 构造函数：创建含 10 个元素的
                               // std::vector，所有元素的值都是 20
std::vector<int> v2{10, 20};   // 使用 std::initializer_list 构造函数：
                               // 创建含 2 个元素的 std::vector，
                               // 元素的值是 10 和 20
```

不过，让我们从 `std::vector` 抽身出来，也从有关小括号、花括号和构造函数重载决议规则的细节中抽身出来。这段讨论有两个主要收获。第一，作为类的作者，你需要意识到：如果你重载的构造函数集合中包含一个或多个接受 `std::initializer_list` 的函数，那么使用花括号初始化的客户端代码可能只看得见 `std::initializer_list` 那些重载。因此，最好把你的构造函数设计成：调用哪个重载不受客户端使用小括号还是花括号的影响。换句话说，要从如今被视为 `std::vector` 接口设计之错误的做法中吸取教训，设计你的类来避免它。

一个推论是：如果你有一个不含 `std::initializer_list` 构造函数的类，而你新增了一个，那么使用花括号初始化的客户端代码可能会发现，原本解析到非 `std::initializer_list` 构造函数的调用，现在解析到了新函数上。当然，这种事在你往重载集合中新增函数时都可能发生：原本解析到某个旧重载的调用，可能开始调用新函数。与 `std::initializer_list` 构造函数重载的不同之处在于：`std::initializer_list` 重载不只是与其他重载竞争，它还会把别的重载遮蔽到几乎不被考虑的地步。所以，添加这类重载务必三思。

第二个教训是：作为类的使用者，创建对象时你必须在小括号和花括号之间仔细选择。大多数开发者最终会选定一种分隔符作为默认，只在不得不为之时才用另一种。默认用花括号的人，被它无可匹敌的适用范围、它对窄化转换的禁止，以及它对 C++ 最令人头疼的解析的免疫所吸引。这些人明白，在某些情形下（例如创建一个具有给定大小和初始元素值的 `std::vector`），必须用小括号。另一方面，「小括号派」把小括号当作默认的实参分隔符。他们欣赏它与 C++98 语法传统的一致性、它能避开 `auto` 推导出 `std::initializer_list` 的问题，以及他们知道自己的对象创建调用不会被 `std::initializer_list` 构造函数悄悄带偏。他们承认，有时非花括号不可（例如创建持有特定值的容器）。两种做法孰优孰劣并无共识，所以我的建议是选定一种并一致地使用它。

如果你是模板的作者，小括号与花括号在对象创建上的紧张关系可能格外令人沮丧，因为一般来说，你无法知道该用哪一种。例如，假设你想用任意多个实参创建一个任意类型的对象。可变模板让这件事在概念上变得直截了当：

```cpp
template<typename T,        // 要创建的对象的类型
         typename... Ts>    // 要使用的实参的类型
void doSomeWork(Ts&&... params)
{
    create local T object from params...
    …
}
```

有两种办法把那行伪代码变成真代码（关于 `std::forward` 的信息见条款 25）：

```cpp
T localObject(std::forward<Ts>(params)...);   // 用小括号
T localObject{std::forward<Ts>(params)...};   // 用花括号
```

那么看看这段调用代码：

```cpp
std::vector<int> v;
…
doSomeWork<std::vector<int>>(10, 20);
```

如果 `doSomeWork` 创建 `localObject` 时用小括号，结果是含 10 个元素的 `std::vector`。如果 `doSomeWork` 用花括号，结果是含 2 个元素的 `std::vector`。哪一个才是对的？`doSomeWork` 的作者无法知道，只有调用者知道。

这正是标准库函数 `std::make_unique` 和 `std::make_shared` 所面对的问题（见条款 21）。这两个函数的解决办法是：内部使用小括号，并把这一决定作为其接口的一部分写进文档。

> 更灵活的设计是可能的——允许调用者决定模板所生成的函数里该用小括号还是花括号。细节参见 Andrzej 的 C++ 博客 2013 年 6 月 5 日的文章「Intuitive interface — Part I」。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 花括号初始化是适用范围最广的初始化语法，它能阻止窄化转换，并且对 C++ 最令人头疼的解析免疫。
    - 在构造函数重载决议期间，只要有可能，花括号初始化器就会与 `std::initializer_list` 形参匹配，即使其他构造函数看起来匹配得更好。
    - 选用小括号还是花括号会产生显著差别的一个例子是：用两个实参创建 `std::vector<` 数值类型 `>`。
    - 在模板内部创建对象时，在小括号与花括号之间做选择可能很棘手。
