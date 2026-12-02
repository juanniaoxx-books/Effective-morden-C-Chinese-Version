# 条款 15　尽可能使用 constexpr {#emc-15}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 15</div>
<div class="chap-meta"><span>约 2639 字</span><span>阅读约 6 分钟</span><span>12 个代码块</span></div>

!!! abstract "本条要点"
    `constexpr` 对象是 `const` 的，且用编译期已知的值初始化；`constexpr` 函数在传入编译期常量时产生编译期结果，传入运行期值时则像普通函数一样在运行期求值。因此，`constexpr` 对象和函数能被用在比非 `constexpr` 版本宽得多的语境中。但 `constexpr` 也是接口的一部分，声明它就意味着长期承诺：你的对象和函数将受其约束。

如果 C++11 要为「最令人困惑的新词」设一个奖，`constexpr` 大概会拿奖。用在对象上时，它本质上是 `const` 的加强版；可用在函数上时，它的含义却大不相同。把这份困惑理清值得费点功夫，因为当 `constexpr` 恰好对应你想表达的东西时，你肯定想用它。

从概念上说，`constexpr` 表示一个不仅恒定、而且在编译期即已知的值。不过概念只是事情的一部分，因为当 `constexpr` 用于函数时，情况比这更微妙。为了不提前破坏后面的「惊喜结局」，眼下我只说：你不能假定 `constexpr` 函数的结果是 `const` 的，也不能想当然地认为它们的值在编译期已知。也许最耐人寻味的是，这些都是特性。`constexpr` 函数不必产生 `const` 或编译期已知的结果，这是好事！

不过我们先从 `constexpr` 对象谈起。这类对象实际上就是 `const` 的，它们的值也确实在编译期已知。（严格说来，它们的值是在翻译（translation）期间确定的，而翻译不仅包含编译，还包含链接。不过，除非你在为 C++ 编写编译器或链接器，否则这跟你没关系，你可以愉快地当作 `constexpr` 对象的值是在编译期确定的来写程序。）

编译期已知的值享有特权。例如，它们可以被放到只读内存里，而对嵌入式系统开发者来说，这一点可能相当重要。更具普遍意义的是，恒定且在编译期已知的整型值可以用在 C++ 要求整型常量表达式（integral constant expression）的语境中。这类语境包括指定数组大小、整型模板实参（包括 `std::array` 对象的长度）、枚举量取值、对齐说明符，等等。如果你想用变量来做这类事，那你肯定想把它声明为 `constexpr`，因为这样编译器就会确保它具有编译期值：

```cpp
int sz;                              // 非 constexpr 变量
…
constexpr auto arraySize1 = sz;      // 错误！sz 的值
                                     // 在编译期未知
std::array<int, sz> data1;           // 错误！同样的问题
constexpr auto arraySize2 = 10;      // 没问题，10 是
                                     // 编译期常量
std::array<int, arraySize2> data2;   // 没问题，arraySize2
                                     // 是 constexpr
```

注意 `const` 并不提供与 `constexpr` 相同的保证，因为 `const` 对象不必用编译期已知的值来初始化：

```cpp
int sz;                              // 同前
…
const auto arraySize = sz;           // 没问题，arraySize 是
                                     // sz 的 const 副本
std::array<int, arraySize> data;     // 错误！arraySize 的值
                                     // 在编译期未知
```

简而言之，所有 `constexpr` 对象都是 `const`，但并非所有 `const` 对象都是 `constexpr`。如果你想让编译器保证某个变量的值可以用在要求编译期常量的语境中，该拿的工具是 `constexpr`，而不是 `const`。

当 `constexpr` 函数参与进来时，`constexpr` 对象的用法就变得更有意思了。这类函数在传入编译期常量时产生编译期常量；如果传入的值要到运行期才已知，它们就产生运行期值。这听起来像是你不知道它们会做什么，但那种想法是错的。正确的看法是这样的：

- `constexpr` 函数可以用在要求编译期常量的语境中。如果你在这种语境中传给 `constexpr` 函数的实参值在编译期已知，结果就会在编译期算出来。只要其中任何一个实参的值在编译期未知，你的代码就会被拒绝。
- 当 `constexpr` 函数被传入一个或多个编译期未知的值时，它就表现得像普通函数，在运行期计算其结果。这意味着你不需要为同一种操作写两个函数，一个供编译期常量用，一个供其余所有值用。`constexpr` 函数一个全包。

假设我们需要一个数据结构，用来保存一个能以多种方式运行的实验的结果。例如，实验过程中照明强度可以是高、低或关，风扇转速和温度等也是如此。如果有 `n` 个与实验相关的环境条件，每个条件有三种可能状态，那么组合数就是 3ⁿ。于是，要保存所有条件组合下的实验结果，就需要一个能容纳 3ⁿ 个值的数据结构。假设每个结果都是 `int`，且 `n` 在编译期已知（或可在编译期算出），那么 `std::array` 可能是个合理的数据结构选择。但我们需要一种在编译期计算 3ⁿ 的办法。C++ 标准库提供了 `std::pow`，它正是我们需要的数学功能，但就我们的目的而言，它有两个问题。第一，`std::pow` 作用于浮点类型，而我们需要整型结果。第二，`std::pow` 不是 `constexpr`（也就是说，不保证在传入编译期值时返回编译期结果），所以我们不能用它来指定 `std::array` 的大小。

幸运的是，我们可以自己写所需的 `pow`。稍后我就演示怎么写，先看看它可以如何声明和使用：

```cpp
constexpr                                    // pow 是 constexpr 函数，
int pow(int base, int exp) noexcept          // 且从不抛异常
{
    …                                        // 实现见下文
}
constexpr auto numConds = 5;                 // 条件个数
std::array<int, pow(3, numConds)> results;   // results 含有
                                             // 3^numConds
                                             // 个元素
```

回想一下，`pow` 前面的 `constexpr` 并不是说 `pow` 返回 `const` 值，而是说如果 `base` 和 `exp` 是编译期常量，`pow` 的结果就可以用作编译期常量。如果 `base` 和/或 `exp` 不是编译期常量，`pow` 的结果就会在运行期计算。这意味着 `pow` 不仅能用来做「在编译期算出 `std::array` 大小」这类事，也能用在运行期语境中，例如：

```cpp
auto base = readFromDB("base");      // 在运行期获取
auto exp = readFromDB("exponent");   // 这些值
auto baseToExp = pow(base, exp);     // 在运行期调用
                                     // pow 函数
```

因为 `constexpr` 函数必须能在传入编译期值时返回编译期结果，所以对它们的实现有所限制。这些限制在 C++11 与 C++14 中并不相同。

在 C++11 中，`constexpr` 函数最多只能包含一条可执行语句：`return`。这听起来比实际限制更严，因为有两个技巧可以把 `constexpr` 函数的表现力扩展到超出你想象的程度。第一，可以用条件运算符「`?:`」代替 `if-else` 语句；第二，可以用递归代替循环。于是 `pow` 可以这样实现：

```cpp
constexpr int pow(int base, int exp) noexcept
{
    return (exp == 0 ? 1 : base * pow(base, exp - 1));
}
```

这样可行，但很难想象除了硬核函数式程序员，还有谁会认为它漂亮。在 C++14 中，对 `constexpr` 函数的限制大大放松，于是下面这种实现成为可能：

```cpp
constexpr int pow(int base, int exp) noexcept   // C++14
{
    auto result = 1;
    for (int i = 0; i < exp; ++i) result *= base;
    return result;
}
```

`constexpr` 函数的形参和返回值被限定为字面类型（literal type），这基本上是指其值能在编译期确定的类型。在 C++11 中，除 `void` 之外的所有内置类型都符合要求，但用户自定义类型也可以是字面类型，因为构造函数和其他成员函数都可以是 `constexpr`：

```cpp
class Point {
public:
    constexpr Point(double xVal = 0, double yVal = 0) noexcept
        : x(xVal), y(yVal)
    {}
    constexpr double xValue() const noexcept { return x; }
    constexpr double yValue() const noexcept { return y; }
    void setX(double newX) noexcept { x = newX; }
    void setY(double newY) noexcept { y = newY; }
private:
    double x, y;
};
```

这里 `Point` 的构造函数可以声明为 `constexpr`，因为如果传给它的实参在编译期已知，所构造的 `Point` 的数据成员的值也能在编译期已知。因此这样初始化的 `Point` 可以是 `constexpr` 的：

```cpp
constexpr Point p1(9.4, 27.7);   // 没问题，编译期「运行」
                                 // constexpr 构造函数
constexpr Point p2(28.8, 5.3);   // 也没问题
```

类似地，取值函数 `xValue` 和 `yValue` 也可以是 `constexpr` 的，因为如果它们是在一个值在编译期已知的 `Point` 对象（例如一个 `constexpr` 的 `Point` 对象）上调用，数据成员 `x` 和 `y` 的值就能在编译期已知。这就使得编写调用 `Point` 取值函数的 `constexpr` 函数、并用这类函数的结果初始化 `constexpr` 对象成为可能：

```cpp
constexpr
Point midpoint(const Point& p1, const Point& p2) noexcept
{
    return { (p1.xValue() + p2.xValue()) / 2,      // 调用 constexpr
             (p1.yValue() + p2.yValue()) / 2 };    // 成员函数
}
constexpr auto mid = midpoint(p1, p2);   // 用 constexpr 函数的
                                         // 结果初始化 constexpr
                                         // 对象
```

这非常令人兴奋。这意味着对象 `mid` 虽然其初始化涉及对构造函数、取值函数和一个非成员函数的调用，却可以在只读内存中创建！这意味着你可以把像 `mid.xValue() * 10` 这样的表达式用在模板实参里，或用在指定枚举量取值的表达式里！这意味着编译期所做的工作与运行期所做的工作之间那条历来相当严格的界线开始模糊，一些历来在运行期完成的计算可以迁移到编译期。参与这种迁移的代码越多，你的软件运行得越快。（不过编译可能更耗时。）

> 因为 `Point::xValue` 返回 `double`，所以 `mid.xValue() * 10` 的类型也是 `double`。浮点类型不能用来实例化模板，也不能用来指定枚举量的值，但它们可以作为更大的、产生整型结果的表达式的一部分。例如，`static_cast<int>(mid.xValue() * 10)` 就可以用来实例化模板或指定枚举量的值。

在 C++11 中，有两条限制使 `Point` 的成员函数 `setX` 和 `setY` 无法声明为 `constexpr`。第一，它们修改自己所操作的对象，而在 C++11 中，`constexpr` 成员函数隐式就是 `const` 的。第二，它们的返回类型是 `void`，而 `void` 在 C++11 中不是字面类型。这两条限制在 C++14 中都被取消，所以在 C++14 中，连 `Point` 的 setter 也可以是 `constexpr`：

```cpp
class Point {
public:
    …
    constexpr void setX(double newX) noexcept   // C++14
    { x = newX; }
    constexpr void setY(double newY) noexcept   // C++14
    { y = newY; }
    …
};
```

这使得我们可以写出这样的函数：

```cpp
// 返回 p 关于原点的对称点（C++14）
constexpr Point reflection(const Point& p) noexcept
{
    Point result;                 // 创建非 const 的 Point
    result.setX(-p.xValue());     // 设置它的 x、y 值
    result.setY(-p.yValue());
    return result;                // 返回它的副本
}
```

客户端代码可能长这样：

```cpp
constexpr Point p1(9.4, 27.7);          // 同上
constexpr Point p2(28.8, 5.3);
constexpr auto mid = midpoint(p1, p2);
constexpr auto reflectedMid =           // reflectedMid 的值为
    reflection(mid);                    // (-19.1 -16.5)，且在
                                        // 编译期已知
```

本条的建议是尽可能使用 `constexpr`，到这里我希望原因已经清楚：无论 `constexpr` 对象还是 `constexpr` 函数，可用的语境范围都比非 `constexpr` 的对象和函数更广。尽可能使用 `constexpr`，你就能把对象和函数可用的场合最大化。

要注意，`constexpr` 是对象或函数接口的一部分。`constexpr` 宣告「我可以用在 C++ 要求常量表达式的语境中」。如果你把某个对象或函数声明为 `constexpr`，客户端就可以在这样的语境中使用它。如果你后来认为使用 `constexpr` 是个错误并把它去掉，就可能让任意多的客户端代码无法编译。（仅仅为了调试或性能调优而给函数加上 I/O 就可能造成这种问题，因为 `constexpr` 函数中通常不允许 I/O 语句。）「尽可能使用 `constexpr`」中的「尽可能」，有一部分含义就是：你愿意对它施加于对象和函数的约束做出长期承诺。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `constexpr` 对象是 `const` 的，并且用编译期已知的值初始化。
    - `constexpr` 函数在传入值在编译期已知的实参时，可以产生编译期结果。
    - `constexpr` 对象和函数可用的语境范围比非 `constexpr` 的对象和函数更广。
    - `constexpr` 是对象或函数接口的一部分。
