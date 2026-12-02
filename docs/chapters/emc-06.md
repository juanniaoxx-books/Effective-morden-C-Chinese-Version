# 条款 6　当 auto 推导出非预期类型时，使用显式类型初始化的惯用法 {#emc-06}

<div class="chap-en">卷二《Effective Modern C++》 · 第 2 章 auto · Item 6</div>
<div class="chap-meta"><span>约 2685 字</span><span>阅读约 6 分钟</span><span>17 个代码块</span></div>

!!! abstract "本条要点"
    `auto` 推导出的类型并不总是你想要的：`std::vector<bool>` 的 `operator[]` 返回的是代理类 `std::vector<bool>::reference` 的对象，用它初始化 `auto` 变量，会让变量持有指向已销毁临时对象的悬空指针，从而引发未定义行为。这类“不可见”的代理类并不罕见，解决办法不是放弃 `auto`，而是用显式类型初始化惯用法，把初始化表达式转型成你真正想要的类型。该惯用法还能向读者表明，类型转换是刻意的，例如把 `double` 的结果存成 `float` 或 `int`。

条款 5 说明了，用 `auto` 声明变量相比显式指定类型具有若干技术优势，但有时 `auto` 的类型推导想往东，你却想让它往西。例如，假设我有一个函数，它接收一个 `Widget` 并返回一个 `std::vector<bool>`，其中每个 `bool` 表示该 `Widget` 是否提供某项特定功能：

```cpp
std::vector<bool> features(const Widget& w);
```

再假设第 5 位表示该 `Widget` 是否具有高优先级。于是我们可以写出这样的代码：

```cpp
Widget w;
…
bool highPriority = features(w)[5];    // w 是否高优先级？
…
processWidget(w, highPriority);        // 按照优先级
                                       // 处理 w
```

这段代码没有任何问题。它会正常工作。但如果我们做一处看似无害的改动，把 `highPriority` 的显式类型换成 `auto`，

```cpp
auto highPriority = features(w)[5];    // w 是否高优先级？
```

情况就变了。所有代码仍然都能编译，但其行为不再可预测：

```cpp
processWidget(w, highPriority);        // 未定义行为！
```

正如注释所说，现在对 `processWidget` 的调用具有未定义行为。可这是为什么呢？答案很可能会让你吃惊。在使用 `auto` 的代码里，`highPriority` 的类型不再是 `bool`。尽管 `std::vector<bool>` 概念上持有的是 `bool`，但 `std::vector<bool>` 的 `operator[]` 并不返回指向容器内元素的引用（而在 `bool` 以外的所有类型上，`std::vector::operator[]` 返回的正是这种引用）。它返回的是一个 `std::vector<bool>::reference` 类型的对象（一个嵌套在 `std::vector<bool>` 内部的类）。

`std::vector<bool>::reference` 之所以存在，是因为标准规定 `std::vector<bool>` 以紧缩形式表示其 `bool`，每个 `bool` 占一位。这给 `std::vector<bool>` 的 `operator[]` 带来了麻烦，因为 `std::vector<T>` 的 `operator[]` 本应返回 `T&`，而 C++ 禁止对位的引用。既然无法返回 `bool&`，`std::vector<bool>` 的 `operator[]` 就返回一个行为像 `bool&` 的对象。要让这种“像”成立，`std::vector<bool>::reference` 对象必须能在几乎所有 `bool&` 可用的语境中使用。在 `std::vector<bool>::reference` 使这一切得以成立的诸多特性中，有一条是到 `bool` 的隐式转换。（注意：不是到 `bool&`，是到 `bool`。要解释 `std::vector<bool>::reference` 用来模拟 `bool&` 行为的全套技术，会把我们带得太远，所以我只说明一点：这个隐式转换只是一幅更大拼图中的一块石头。）

有了这些信息，再回头看原始代码中的这一部分：

```cpp
bool highPriority = features(w)[5];    // 显式声明
                                       // highPriority 的类型
```

这里，`features` 返回一个 `std::vector<bool>` 对象，并在其上调用 `operator[]`。`operator[]` 返回一个 `std::vector<bool>::reference` 对象，该对象随后被隐式转换成初始化 `highPriority` 所需的 `bool`。于是 `highPriority` 最终得到的是 `features` 返回的 `std::vector<bool>` 中第 5 位的值，正是它应该得到的。

把这与 `highPriority` 改成 `auto` 的声明对比一下：

```cpp
auto highPriority = features(w)[5];    // 推导
                                       // highPriority 的类型
```

同样，`features` 返回一个 `std::vector<bool>` 对象，同样在其上调用 `operator[]`。`operator[]` 依然返回一个 `std::vector<bool>::reference` 对象，但这次有了变化，因为 `auto` 把它推导为 `highPriority` 的类型。`highPriority` 根本没有得到 `features` 返回的 `std::vector<bool>` 中第 5 位的值。

它实际得到的值取决于 `std::vector<bool>::reference` 是如何实现的。一种实现是让这类对象含有一个指针，指向存放被引用位的机器字，再加上该位在这个字中的偏移量。假设采用的正是这种 `std::vector<bool>::reference` 实现，想一想这对 `highPriority` 的初始化意味着什么。

对 `features` 的调用返回一个临时的 `std::vector<bool>` 对象。这个对象没有名字，但为了便于讨论，我称它为 `temp`。`operator[]` 在 `temp` 上被调用，它返回的 `std::vector<bool>::reference` 含有一个指针，指向 `temp` 所管理的位所在的数据结构中的某个字，再加上第 5 位在该字中的偏移量。`highPriority` 是这个 `std::vector<bool>::reference` 对象的副本，所以 `highPriority` 也持有指向 `temp` 中某个字的指针，以及第 5 位对应的偏移量。语句结束时，`temp` 被销毁，因为它是一个临时对象。因此，`highPriority` 含有一个悬空指针（dangling pointer），而这正是对 `processWidget` 的调用中出现未定义行为的原因：

```cpp
processWidget(w, highPriority);        // 未定义行为！
                                       // highPriority 含有
                                       // 悬空指针！
```

`std::vector<bool>::reference` 是代理类（proxy class）的一例：这类类存在的目的，是模拟并增强另一个类型的行为。代理类有多种用途。例如，`std::vector<bool>::reference` 的存在是为了营造一种假象，仿佛 `std::vector<bool>` 的 `operator[]` 返回的是对某一位的引用；而标准库的智能指针类型（见第 4 章）则是把资源管理嫁接到原始指针上的代理类。代理类的实用性早已确立。事实上，设计模式中的“Proxy”是软件设计模式万神殿中最古老的成员之一。

有些代理类被设计成对客户可见。例如 `std::shared_ptr` 和 `std::unique_ptr` 就是如此。另一些代理类则被设计成或多或少不可见。`std::vector<bool>::reference` 就是这种“不可见”代理的一例，它的 `std::bitset` 同胞 `std::bitset::reference` 也一样。

同属这一阵营的，还有一些使用了所谓表达式模板（expression templates）技术的 C++ 库中的类。这类库最初是为了提升数值代码的效率而开发的。例如，给定一个 `Matrix` 类以及 `Matrix` 对象 `m1`、`m2`、`m3` 和 `m4`，表达式

```cpp
Matrix sum = m1 + m2 + m3 + m4;
```

如果 `Matrix` 对象的 `operator+` 返回的是结果的代理而非结果本身，这个表达式就能算得快得多。也就是说，两个 `Matrix` 对象的 `operator+` 会返回一个 `Sum<Matrix, Matrix>` 之类的代理类的对象，而不是 `Matrix` 对象。与 `std::vector<bool>::reference` 和 `bool` 的情形一样，这里也存在从代理类到 `Matrix` 的隐式转换，正是它使得可以用 `=` 右侧表达式所产生的代理对象来初始化 `sum`。（那个对象的类型传统上会编码整个初始化表达式，即类似 `Sum<Sum<Sum<Matrix, Matrix>, Matrix>, Matrix>` 的东西。这显然是一种应当对客户屏蔽掉的类型。）

作为一条普遍规律，“不可见”的代理类与 `auto` 配合得并不好。这类类的对象往往在设计上就不打算活得比单条语句更久，因此创建这些类型的变量，往往会违反库设计的基本假设。`std::vector<bool>::reference` 就是这种情形，而我们已经看到，违反这一假设可能导致未定义行为。

因此，你应当避免这种形式的代码：

```cpp
auto someVar = 类型为“不可见”代理类的表达式;
```

可你怎样才能察觉代理对象正在被使用呢？使用它们的软件不太可能把这件事昭告天下。至少在概念上，它们本该是不可见的！而且，就算你找到了它们，你真的必须放弃 `auto` 以及条款 5 所展示的它的诸多好处吗？

先来看“怎么找到它们”这个问题。尽管“不可见”的代理类在设计上就是为了在日常使用中飞在程序员的雷达之下，但使用它们的库往往会把这些做法写进文档。你对所用库的基本设计决策越熟悉，就越不容易被这些库内部的代理用法打个措手不及。

文档讲不到的地方，头文件可以补上。源码几乎不可能完全隐去代理对象。它们通常由客户需要调用的函数返回，所以函数签名一般会反映出它们的存在。例如，下面是 `std::vector<bool>::operator[]` 的声明：

```cpp
namespace std {                    // 摘自 C++ 标准
  template <class Allocator>
  class vector<bool, Allocator> {
  public:
    …
    class reference { … };
    reference operator[](size_type n);
    …
  };
}
```

假定你知道 `std::vector<T>` 的 `operator[]` 通常返回 `T&`，那么这里 `operator[]` 那种非常规的返回类型，就是正在使用代理类的提示。留意你正在使用的接口，往往就能发现代理类的存在。

在实践中，许多开发者只有在追查莫名其妙的编译问题、或调试出错的单元测试结果时，才会发现代理类的使用。无论你是怎样发现它们的，一旦确定 `auto` 推导出的是代理类的类型而不是被代理的类型，解决办法都不必是放弃 `auto`。`auto` 本身没有问题，问题在于 `auto` 没有推导出你希望它推导出的类型。解决之道是强制进行另一种类型推导。做法就是我所说的显式类型初始化惯用法（the explicitly typed initializer idiom）。

显式类型初始化惯用法的做法是：用 `auto` 声明变量，但把初始化表达式转型为你希望 `auto` 推导出的类型。例如，下面这样用它强制 `highPriority` 成为 `bool`：

```cpp
auto highPriority = static_cast<bool>(features(w)[5]);
```

这里，`features(w)[5]` 一如既往地继续返回一个 `std::vector<bool>::reference` 对象，但转型把表达式的类型变成了 `bool`，`auto` 于是把 `bool` 推导为 `highPriority` 的类型。在运行期，`std::vector<bool>::operator[]` 返回的那个 `std::vector<bool>::reference` 对象会执行它所支持的到 `bool` 的转换；作为该转换的一部分，指向 `features` 返回的 `std::vector<bool>` 的那个仍然有效的指针会被解引用。这样就避开了我们先前的未定义行为。随后，下标 5 被应用到该指针所指的那些位上，得出的 `bool` 值被用来初始化 `highPriority`。

对于 `Matrix` 的例子，显式类型初始化惯用法写出来是这样：

```cpp
auto sum = static_cast<Matrix>(m1 + m2 + m3 + m4);
```

该惯用法的应用并不局限于产生代理类类型的初始化器。当你想强调自己是在刻意创建一个类型不同于初始化表达式所生成类型的变量时，它也很有用。例如，假设你有一个计算某个容差值的函数：

```cpp
double calcEpsilon();    // 返回容差值
```

`calcEpsilon` 显然返回 `double`，但假设你知道就你的应用而言，`float` 的精度已经够用，而你又在乎 `float` 与 `double` 之间的大小差异。你可以声明一个 `float` 变量来存放 `calcEpsilon` 的结果，

```cpp
float ep = calcEpsilon();    // 隐式地把
                             // double → float
```

但这几乎无法宣告“我在刻意降低这个函数返回值的精度”。而用显式类型初始化惯用法的声明则能表明这一点：

```cpp
auto ep = static_cast<float>(calcEpsilon());
```

类似的道理也适用于你刻意把浮点表达式的结果存为整数值的情形。假设你需要计算容器中某个元素的索引，该容器具有随机访问迭代器（例如 `std::vector`、`std::deque` 或 `std::array`），而你得到的是一个介于 `0.0` 和 `1.0` 之间的 `double`，表示所需元素距离容器开头有多远。（`0.5` 表示容器的中部。）再假设你确信算出的索引能放进 `int`。若容器是 `c`，那个 double 是 `d`，你可以这样计算索引，

```cpp
int index = d * c.size();
```

但这掩盖了一个事实：你在有意把右边的 `double` 转换成 `int`。显式类型初始化惯用法让一切变得透明：

```cpp
auto index = static_cast<int>(d * c.size());
```

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - “不可见”的代理类型会让 `auto` 为初始化表达式推导出“错误”的类型。
    - 显式类型初始化惯用法强制 `auto` 推导出你希望它拥有的类型。
