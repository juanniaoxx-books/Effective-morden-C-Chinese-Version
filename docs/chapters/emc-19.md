# 条款 19　使用 std::shared_ptr 管理共享所有权的资源 {#emc-19}

<div class="chap-en">卷二《Effective Modern C++》 · 第 4 章 智能指针 · Item 19</div>
<div class="chap-meta"><span>约 4763 字</span><span>阅读约 11 分钟</span><span>13 个代码块</span></div>

!!! abstract "本条要点"
    `std::shared_ptr` 用共享所有权（shared ownership）把多个指针绑在同一个对象上，由最后一个离开者负责销毁它。为此它需要引用计数（reference count）和一个控制块（control block）：对象本身是原始指针的两倍大，计数的增减必须是原子操作，控制块要动态分配。删除器的类型不影响 `std::shared_ptr` 的类型，但用同一个原始指针构造多个 `std::shared_ptr` 会产生多个控制块，因而重复销毁对象——所以绝不要这么写。

使用带垃圾回收（garbage collection）的语言的程序员，会指着 C++ 程序员为防止资源泄漏而经历的一切哈哈大笑。「多么原始！」他们讥笑道，「难道你没收到 20 世纪 60 年代 Lisp 发来的备忘录吗？机器应当管理资源的生存期，而不是人。」C++ 开发者翻个白眼：「你说的备忘录，是指那个只有内存算资源、而且资源回收时机不确定的备忘录吗？我们更喜欢析构函数的通用性和可预测性，谢谢。」但我们的逞强有一半是虚张声势。垃圾回收确实方便，手工管理生存期也确实像是用石刀和兽皮去搭一个助记记忆电路。为什么我们不能两者兼得：一个像垃圾回收那样自动工作，却又像析构函数那样适用于所有资源、并且时机可预测的系统？

`std::shared_ptr` 就是把这两个世界绑在一起的 C++11 方式。通过 `std::shared_ptr` 访问的对象，其生存期由这些指针以共享所有权（shared ownership）的方式管理。没有哪一个特定的 `std::shared_ptr` 拥有该对象；相反，所有指向它的 `std::shared_ptr` 通力合作，确保在它不再被需要的那一刻销毁它。当最后一个指向某对象的 `std::shared_ptr` 不再指向那里时（例如因为该 `std::shared_ptr` 被销毁，或被改为指向另一个对象），这个 `std::shared_ptr` 就销毁它所指向的对象。与垃圾回收一样，客户端不必操心管理被指向对象的生存期；但与析构函数一样，对象销毁的时机是确定的。

`std::shared_ptr` 只要查询资源的引用计数（reference count），就能知道自己是不是最后一个指向该资源的指针——引用计数是与资源关联的一个值，记录着有多少个 `std::shared_ptr` 指向它。`std::shared_ptr` 的构造函数递增这个计数（通常是——见下文），析构函数递减它，拷贝赋值运算符则两者都做。（如果 `sp1` 和 `sp2` 是指向不同对象的 `std::shared_ptr`，赋值「`sp1` = `sp2;`」会修改 `sp1`，使它指向 `sp2` 所指的对象。该赋值的净效果是：原先由 `sp1` 所指对象的引用计数被递减，而由 `sp2` 所指对象的引用计数被递增。）如果某个 `std::shared_ptr` 在执行递减之后发现引用计数为零，就说明不再有 `std::shared_ptr` 指向该资源，于是这个 `std::shared_ptr` 销毁它。

引用计数的存在带来了一些性能上的后果：

- `std::shared_ptr` 的大小是原始指针的两倍，因为它在内部既包含一个指向资源的原始指针，也包含一个指向该资源引用计数的原始指针。²

- 引用计数所需的内存必须动态分配。从概念上说，引用计数与被指向的对象相关联，但被指向的对象对此一无所知。因此它们没有地方存放引用计数。（一个令人愉快的结果是：任何对象——甚至内置类型的对象——都可以由 `std::shared_ptr` 管理。）条款 21 说明，当 `std::shared_ptr` 由 `std::make_shared` 创建时，动态分配的开销可以避免，但在有些情况下无法使用 `std::make_shared`。无论哪种情况，引用计数都作为动态分配的数据存放。

- 引用计数的递增和递减必须是原子的，因为不同线程中可能同时有读者和写者。例如，一个线程中指向某资源的 `std::shared_ptr` 可能正在执行其析构函数（因而递减它所指向资源的引用计数），而另一个线程中指向同一对象的 `std::shared_ptr` 可能正在被拷贝（因而递增同一个引用计数）。原子操作通常比非原子操作慢，所以尽管引用计数通常只有一个字长，你也应当假定读写它的代价相对高昂。

> ² 标准并不要求采用这种实现，但我所熟悉的每一个标准库实现都采用了它。

我在写 `std::shared_ptr` 的构造函数「通常」会递增其指向对象的引用计数时，是否勾起了你的好奇？创建一个指向某对象的 `std::shared_ptr` 总会多出一个指向该对象的 `std::shared_ptr`，那我们为什么不是总要递增引用计数呢？

原因就是移动构造。用一个 `std::shared_ptr` 移动构造另一个 `std::shared_ptr`，会把源 `std::shared_ptr` 置为空，这意味着旧的 `std::shared_ptr` 在新 `std::shared_ptr` 开始指向资源的那一刻就不再指向它了。因此，不需要任何引用计数操作。所以移动 `std::shared_ptr` 比拷贝它们更快：拷贝需要递增引用计数，移动则不需要。这对赋值同样成立，所以移动构造比拷贝构造快，移动赋值比拷贝赋值快。

与 `std::unique_ptr`（见条款 18）一样，`std::shared_ptr` 也以 `delete` 作为默认的资源销毁机制，但它同样支持自定义删除器。不过，这种支持的设计与 `std::unique_ptr` 的不同。对于 `std::unique_ptr`，删除器的类型是智能指针类型的一部分。对于 `std::shared_ptr`，则不是：

```cpp
auto loggingDel = [](Widget *pw)      // 自定义删除器
{                                     // （同条款 18）
    makeLogEntry(pw);
    delete pw;
};

std::unique_ptr<                      // 删除器类型是
    Widget, decltype(loggingDel)      // 指针类型的一部分
    > upw(new Widget, loggingDel);

std::shared_ptr<Widget>               // 删除器类型不是
    spw(new Widget, loggingDel);      // 指针类型的一部分
```

`std::shared_ptr` 的设计更灵活。考虑两个 `std::shared_ptr<Widget>`，它们的自定义删除器类型各不相同（例如，因为自定义删除器是通过 lambda 表达式指定的）：

```cpp
auto customDeleter1 = [](Widget *pw) { … };   // 自定义删除器，
auto customDeleter2 = [](Widget *pw) { … };   // 类型各不相同

std::shared_ptr<Widget> pw1(new Widget, customDeleter1);
std::shared_ptr<Widget> pw2(new Widget, customDeleter2);
```

因为 `pw1` 和 `pw2` 类型相同，它们可以放进一个存放该类型对象的容器：

```cpp
std::vector<std::shared_ptr<Widget>> vpw{ pw1, pw2 };
```

它们也可以相互赋值，还可以各自传给一个形参类型为 `std::shared_ptr<Widget>` 的函数。这些事对于自定义删除器类型不同的 `std::unique_ptr` 都做不到，因为自定义删除器的类型会影响 `std::unique_ptr` 的类型。

与 `std::unique_ptr` 的另一处不同是，指定自定义删除器不会改变 `std::shared_ptr` 对象的大小。无论删除器是什么，一个 `std::shared_ptr` 对象都是两个指针大小。这是好消息，但它应当让你隐约感到不安。自定义删除器可以是函数对象，而函数对象可以包含任意多的数据。这意味着它们可能任意大。一个 `std::shared_ptr` 怎么可能在不占用更多内存的情况下引用一个任意大的删除器？它做不到。它可能不得不占用更多内存。不过，那块内存并不属于 `std::shared_ptr` 对象本身。它在堆上；或者，如果 `std::shared_ptr` 的创建者利用了 `std::shared_ptr` 对自定义分配器的支持，那它就在该分配器所管理的内存所在之处。我前面说过，一个 `std::shared_ptr` 对象包含一个指向其所指对象引用计数的指针。这没错，但有点误导，因为引用计数只是一个更大的数据结构的一部分，这个结构称为控制块（control block）。每个由 `std::shared_ptr` 管理的对象都有一个控制块。控制块里除了引用计数，还包含自定义删除器的一份副本（如果指定了的话）。如果指定了自定义分配器，控制块里也包含它的一份副本。控制块还可能包含其他数据，其中包括条款 21 会讲到的、称为弱计数（weak count）的次级引用计数，但本条中我们忽略这类数据。我们可以把与 `std::shared_ptr<T>` 对象相关的内存想象成这样：

```text
std::shared_ptr<T>
├─ Ptr to T ─────────────▶ T Object
└─ Ptr to Control Block ─▶ Control Block
                          ├─ Reference Count
                          ├─ Weak Count
                          └─ Other Data (e.g., custom deleter, allocator, etc.)
```

一个对象的控制块由创建第一个指向该对象的 `std::shared_ptr` 的那个函数建立。至少按理说应当如此。一般而言，一个创建指向某对象的 `std::shared_ptr` 的函数，无法知道是否已有别的 `std::shared_ptr` 指向该对象，因此采用下面这些关于控制块创建的规则：

- `std::make_shared`（见条款 21）总是创建控制块。它制造一个新对象来指向，所以在调用 `std::make_shared` 时，该对象肯定还没有控制块。

- 当用一个唯一所有权指针（即 `std::unique_ptr` 或 `std::auto_ptr`）构造 `std::shared_ptr` 时，会创建控制块。唯一所有权指针不使用控制块，所以被指向的对象应当没有控制块。（作为其构造的一部分，`std::shared_ptr` 接管被指向对象的所有权，因此那个唯一所有权指针被置为空。）

- 当以原始指针调用 `std::shared_ptr` 构造函数时，它会创建一个控制块。如果你是想从一个已经有控制块的对象创建 `std::shared_ptr`，那你大概会传一个 `std::shared_ptr` 或 `std::weak_ptr`（见条款 20）作为构造实参，而不是原始指针。以 `std::shared_ptr` 或 `std::weak_ptr` 为构造实参的 `std::shared_ptr` 构造函数不会创建新的控制块，因为它们可以依靠传给它们的智能指针去指向任何必要的控制块。

这些规则的一个后果是：用同一个原始指针构造多个 `std::shared_ptr`，会让你免费搭上未定义行为的粒子加速器，因为被指向的对象会有多个控制块。多个控制块意味着多个引用计数，而多个引用计数意味着该对象会被销毁多次（每个引用计数一次）。这意味着像这样的代码糟糕、糟糕、糟糕透了：

```cpp
auto pw = new Widget;                          // pw 是原始指针
…
std::shared_ptr<Widget> spw1(pw, loggingDel);  // 为 *pw 创建
                                               // 控制块
…
std::shared_ptr<Widget> spw2(pw, loggingDel);  // 为 *pw 创建
                                               // 第 2 个控制块！
```

创建指向动态分配对象的原始指针 `pw` 这件事本身就不妥，因为它违背了贯穿本章的建议：优先选用智能指针而非原始指针。（如果你已经忘了这条建议的理由，不妨回去复习一下。）但先把这一点放一边。创建 `pw` 的那一行在风格上令人厌恶，但至少它不会导致程序行为未定义。

现在，`spw1` 的构造函数是以原始指针调用的，所以它为被指向的东西创建了一个控制块（因而也创建了一个引用计数）。在这里，那就是 `*pw`（即 `pw` 所指的对象）。这本身没问题，但 `spw2` 的构造函数是以同一个原始指针调用的，所以它也为 `*pw` 创建了一个控制块（因而也创建了一个引用计数）。于是 `*pw` 有了两个引用计数，每个最终都会变成零，而这最终会导致试图销毁 `*pw` 两次。第二次销毁就是未定义行为的来源。

这里关于 `std::shared_ptr` 的用法至少有两点教训。第一，尽量避免把原始指针传给 `std::shared_ptr` 构造函数。通常的替代做法是使用 `std::make_shared`（见条款 21），但在上面的例子里我们用了自定义删除器，而 `std::make_shared` 做不到这一点。第二，如果你必须把原始指针传给 `std::shared_ptr` 构造函数，那就直接传 `new` 的结果，而不要经过一个原始指针变量。如果把上面代码的第一部分改写成这样，

```cpp
std::shared_ptr<Widget> spw1(new Widget,  // 直接使用 new
                             loggingDel);
```

那就远没有那么大的诱惑去用同一个原始指针创建第二个 `std::shared_ptr`。相反，创建 `spw2` 的代码作者自然会拿 `spw1` 作为初始化实参（也就是说，会调用 `std::shared_ptr` 的拷贝构造函数），而这完全不会带来问题：

```cpp
std::shared_ptr<Widget> spw2(spw1);  // spw2 使用与 spw1
                                     // 相同的控制块
```

使用原始指针变量作为 `std::shared_ptr` 构造实参，还可能以一种特别令人意外的方式导致多个控制块，这就涉及 `this` 指针。假设我们的程序用 `std::shared_ptr` 管理 `Widget` 对象，并且有一个数据结构记录已经处理过的 `Widget`：

```cpp
std::vector<std::shared_ptr<Widget>> processedWidgets;
```

再假设 `Widget` 有一个执行处理工作的成员函数：

```cpp
class Widget {
public:
    …
    void process();
    …
};
```

下面是 `Widget::process` 一个看起来合理的做法：

```cpp
void Widget::process()
{
    …                                    // 处理这个 Widget
    processedWidgets.emplace_back(this); // 把它加入已处理的
}                                        // Widget 列表；
                                         // 这是错的！
```

说它错误的注释已经说明了一切——至少说明了大部分。（错的是传入 `this` 这件事，而不是使用 `emplace_back`。如果你不熟悉 `emplace_back`，见条款 42。）这段代码能编译，但它把一个原始指针（`this`）传给了存放 `std::shared_ptr` 的容器。这样构造出来的 `std::shared_ptr` 会为被指向的 `Widget`（即 `*this`）创建一个新的控制块。这听起来无害，直到你意识到：如果在该成员函数之外已经有 `std::shared_ptr` 指向这个 `Widget`，那这一局就胜负已定，等着未定义行为吧。

`std::shared_ptr` 的 API 里就为这类情形提供了设施。它的名字大概是标准 C++ 库里最古怪的：`std::enable_shared_from_this`。那是一个基类模板，如果你想让自己类的对象由 `std::shared_ptr` 管理，同时又能安全地从 `this` 指针创建 `std::shared_ptr`，就继承它。在我们的例子里，`Widget` 会这样继承：

```cpp
class Widget: public std::enable_shared_from_this<Widget> {
public:
    …
    void process();
    …
};
```

如我所说，`std::enable_shared_from_this` 是一个基类模板。它的类型形参始终是派生类的名字，所以 `Widget` 继承自 `std::enable_shared_from_this<Widget>`。如果「派生类继承一个以该派生类为模板实参的基类」这个想法让你头疼，那就试着别去想它。这段代码完全合法，其背后的设计模式如此成熟，以至于有了一个标准名称，尽管这个名字几乎和 `std::enable_shared_from_this` 一样古怪。这个名字是奇异递归模板模式（The Curiously Recurring Template Pattern，CRTP）。如果你想了解更多，就放出你的搜索引擎吧，因为这里我们得回到 `std::enable_shared_from_this`。

`std::enable_shared_from_this` 定义了一个成员函数，它创建一个指向当前对象的 `std::shared_ptr`，但不会重复创建控制块。这个成员函数是 `shared_from_this`，每当你想得到一个与 `this` 指针指向同一对象的 `std::shared_ptr` 时，就在成员函数里用它。下面是 `Widget::process` 的一个安全实现：

```cpp
void Widget::process()
{
    // 同前，处理这个 Widget
    …
    // 把指向当前对象的 std::shared_ptr 加入 processedWidgets
    processedWidgets.emplace_back(shared_from_this());
}
```

在内部，`shared_from_this` 查找当前对象的控制块，并创建一个引用该控制块的新 `std::shared_ptr`。这一设计依赖于当前对象已经关联了一个控制块。要做到这一点，必须已存在一个指向当前对象的 `std::shared_ptr`（例如调用 `shared_from_this` 的成员函数之外的那个）。如果不存在这样的 `std::shared_ptr`（即当前对象没有关联的控制块），行为就是未定义的，尽管 `shared_from_this` 通常会抛出一个异常。

为了防止客户端在还没有 `std::shared_ptr` 指向对象时就调用那些会调用 `shared_from_this` 的成员函数，继承自 `std::enable_shared_from_this` 的类常常把构造函数声明为 `private`，让客户端通过调用返回 `std::shared_ptr` 的工厂函数来创建对象。例如，`Widget` 可以长这样：

```cpp
class Widget: public std::enable_shared_from_this<Widget> {
public:
    // 完美转发实参给私有构造函数的工厂函数
    template<typename... Ts>
    static std::shared_ptr<Widget> create(Ts&&... params);

    …
    void process();   // 同前
    …
private:
    …                 // 构造函数
};
```

到这时，你可能只能隐约记得：我们讨论控制块，是出于想理解 `std::shared_ptr` 相关开销的动机。既然已经明白了如何避免创建过多的控制块，那就回到最初的话题吧。

控制块通常只有几个字长，尽管自定义删除器和分配器可能让它更大。常见的控制块实现比你预想的要精巧。它用到了继承，甚至还有一个虚函数。（这个虚函数用来确保被指向的对象被正确销毁。）这意味着使用 `std::shared_ptr` 也要付出控制块所用虚函数机制的开销。

读过了动态分配的控制块、任意大的删除器和分配器、虚函数机制以及原子引用计数操作之后，你对 `std::shared_ptr` 的热情可能有所消退。这没关系。它们并不是每个资源管理问题的最佳方案。但就其所提供的功能而言，`std::shared_ptr` 索取的代价非常合理。在典型情况下——使用默认删除器和默认分配器，并且 `std::shared_ptr` 由 `std::make_shared` 创建——控制块只有大约三个字长，而且其分配基本上是免费的。（它被并入了为被指向对象所做的那次内存分配中。细节见条款 21。）解引用一个 `std::shared_ptr` 并不比解引用原始指针更昂贵。执行需要操作引用计数的操作（例如拷贝构造、拷贝赋值、销毁）会涉及一两次原子操作，但这些操作通常对应单条机器指令，所以尽管它们与非原子指令相比可能昂贵，却仍然只是单条指令。控制块里的虚函数机制通常每个由 `std::shared_ptr` 管理的对象只用一次：在对象被销毁时。

作为这些相当适度的代价的交换，你得到了对动态分配资源的自动生存期管理。大多数时候，使用 `std::shared_ptr` 远远优于试图手工管理共享所有权对象的生存期。如果你开始怀疑自己是否负担得起使用 `std::shared_ptr` 的代价，那就重新考虑一下你是否真的需要共享所有权。如果独占所有权够用、甚至只是可能够用，那么 `std::unique_ptr` 是更好的选择。它的性能特征接近原始指针，而从 `std::unique_ptr`「升级」到 `std::shared_ptr` 也很容易，因为可以由一个 `std::unique_ptr` 创建 `std::shared_ptr`。

反过来则不成立。一旦你把资源的生存期管理交给了 `std::shared_ptr`，就再也不能反悔。即便引用计数为一，你也无法收回资源的所有权，比如让一个 `std::unique_ptr` 来管理它。资源与指向它的 `std::shared_ptr` 之间的所有权契约属于「至死方休」那一类：没有离婚，没有撤销，也没有特许。

`std::shared_ptr` 还有一件事做不到，那就是处理数组。这又是与 `std::unique_ptr` 的一处不同：`std::shared_ptr` 的 API 只为指向单个对象的指针设计。没有 `std::shared_ptr<T[]>`。时不时会有「聪明」的程序员灵光一闪，想用 `std::shared_ptr<T>` 指向一个数组，并指定一个自定义删除器来执行数组形式的 delete（即 `delete[]`）。这可以设法编译通过，但它是个糟透了的主意。首先，`std::shared_ptr` 不提供 `operator[]`，所以要索引数组就得用基于指针算术的别扭表达式。其次，`std::shared_ptr` 支持从派生类到基类的指针转换，这对单对象有意义，但用在数组上会在类型系统里开出漏洞。（正因如此，`std::unique_ptr<T[]>` 的 API 禁止这类转换。）最重要的是，考虑到 C++11 提供了多种替代内置数组的选择（例如 `std::array`、`std::vector`、`std::string`），声明一个指向「笨」数组的智能指针，几乎总是设计糟糕的标志。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `std::shared_ptr` 为任意资源的共享生存期管理提供了便利，其程度接近垃圾回收。
    - 与 `std::unique_ptr` 相比，`std::shared_ptr` 对象通常大两倍，要为控制块付出开销，并且需要原子性的引用计数操作。
    - 默认的资源销毁通过 `delete` 完成，但也支持自定义删除器。删除器的类型对 `std::shared_ptr` 的类型没有影响。
    - 避免用原始指针类型的变量创建 `std::shared_ptr`。
