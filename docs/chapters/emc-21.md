# 条款 21　优先选用 std::make_unique 和 std::make_shared，而非直接使用 new {#emc-21}

<div class="chap-en">卷二《Effective Modern C++》 · 第 4 章 智能指针 · Item 21</div>
<div class="chap-meta"><span>约 4112 字</span><span>阅读约 10 分钟</span><span>20 个代码块</span></div>

!!! abstract "本条要点"
    `make` 函数把实参完美转发给动态分配对象的构造函数，并返回指向该对象的智能指针（smart pointer），因而免去了重复书写类型，也消除了「`new` 出来的裸指针在交给智能指针之前先抛出异常」这一泄漏窗口。对 `std::make_shared` 而言，它还能把对象与控制块放进同一块内存，只做一次分配，代码更小更快。但它不支持自定义删除器和花括号初始化列表，对自带 `operator new`/`operator delete` 的类也不适用；当大对象配上长寿的 `std::weak_ptr` 时，推迟释放内存反而会抬高内存峰值。

让我们先为 `std::make_unique` 和 `std::make_shared` 拉平起跑线。`std::make_shared` 是 C++11 的一部分，但遗憾的是，`std::make_unique` 不是。它直到 C++14 才加入标准库。如果你用的是 C++11，不必担心，因为一个基础版本的 `std::make_unique` 很容易自己写出来。看这里：

```cpp
template<typename T, typename... Ts>
std::unique_ptr<T> make_unique(Ts&&... params)
{
    return std::unique_ptr<T>(new T(std::forward<Ts>(params)...));
}
```

如你所见，`make_unique` 只是把自己的形参完美转发给待创建对象的构造函数，用 `new` 产生的裸指针构造一个 `std::unique_ptr`，再返回这样构造出来的 `std::unique_ptr`。这个版本不支持数组，也不支持自定义删除器（见条款 18），但它说明：只要花一点点力气，需要时你就能自己造出 `make_unique`。³ 只要记住别把你的版本放进命名空间 `std`，因为当你升级到 C++14 的标准库实现时，你不会希望它与厂商提供的版本冲突。

> ³ 要用尽可能小的力气做出功能完整的 `make_unique`，可以去找催生它的那份标准化文档，然后照抄其中的实现。你要的文档是 Stephan T. Lavavej 的 N3656，日期为 2013-04-18。

`std::make_unique` 和 `std::make_shared` 是三个 `make` 函数中的两个。所谓 `make` 函数，就是接受任意一组实参，把它们完美转发给某个动态分配对象的构造函数，并返回指向该对象的智能指针的函数。第三个 `make` 函数是 `std::allocate_shared`。它的行为与 `std::make_shared` 一样，只是第一个实参是用来做动态内存分配的分配器对象。

哪怕只是最粗略地比较一下用与不用 `make` 函数创建智能指针的写法，也能看出优先使用这类函数的第一个理由。考虑：

```cpp
auto upw1(std::make_unique<Widget>());      // 使用 make 函数
std::unique_ptr<Widget> upw2(new Widget);   // 不使用 make 函数

auto spw1(std::make_shared<Widget>());      // 使用 make 函数
std::shared_ptr<Widget> spw2(new Widget);   // 不使用 make 函数
```

我已经把本质差别标了出来：使用 `new` 的版本要重复写出被创建的类型，`make` 函数则不必。重复类型违反软件工程的一条要旨：应当避免代码重复。源码中的重复会增加编译时间，可能导致目标码膨胀，通常还会让代码库更难使用。重复常常演化成前后不一致的代码，而代码库中的不一致又常常引出缺陷。此外，同一个东西写两遍比写一遍更费力，而谁又不喜欢减轻打字负担呢？

偏好 `make` 函数的第二个理由与异常安全性（exception safety）有关。假设我们有一个按某种优先级处理 `Widget` 的函数：

```cpp
void processWidget(std::shared_ptr<Widget> spw, int priority);
```

按值传递 `std::shared_ptr` 看起来可疑，但条款 41 解释说，如果 `processWidget` 总是复制这个 `std::shared_ptr`（例如把它存进一个记录已处理 `Widget` 的数据结构），这可以是一个合理的设计选择。

现在假设我们有一个计算相应优先级的函数，

```cpp
int computePriority();
```

并且在调用 `processWidget` 时用了它，同时用 `new` 而不是 `std::make_shared`：

```cpp
processWidget(std::shared_ptr<Widget>(new Widget),  // 潜在的
              computePriority());                   // 资源泄漏！
```

正如注释所说，这段代码可能泄漏 `new` 变出来的那个 `Widget`。但怎么会呢？调用方和被调函数用的都是 `std::shared_ptr`，而 `std::shared_ptr` 的设计目的就是防止资源泄漏。当最后一个指向某处的 `std::shared_ptr` 消失时，它们会自动销毁所指之物。如果处处人人都在用 `std::shared_ptr`，这段代码怎么可能泄漏？

答案与编译器把源码翻译成目标码的方式有关。运行时，函数的实参必须先求值，函数才能被调用，所以在 `processWidget` 的这次调用中，`processWidget` 开始执行之前必须发生以下事情：

- 表达式 `"new Widget"` 必须被求值，也就是必须在堆上创建一个 `Widget`。
- 负责管理 `new` 所产生指针的那个 `std::shared_ptr<Widget>` 的构造函数必须被执行。
- `computePriority` 必须运行。

编译器并不被要求按这个顺序生成执行代码。`"new Widget"` 必须在 `std::shared_ptr` 构造函数被调用之前执行，因为这个 `new` 的结果要作为该构造函数的实参；但 `computePriority` 可以在这些调用之前执行，可以在其后执行，也可以——关键在于——在它们之间执行。也就是说，编译器可能生成这样的代码，按此顺序执行各操作：

1. 执行 `"new Widget"`。
2. 执行 `computePriority`。
3. 运行 `std::shared_ptr` 构造函数。

如果生成了这样的代码，而运行时 `computePriority` 抛出了异常，那么第 1 步动态分配的 `Widget` 就会泄漏，因为它永远不会被存进那个本应在第 3 步开始管理它的 `std::shared_ptr`。

使用 `std::make_shared` 可以避免这个问题。调用代码会写成这样：

```cpp
processWidget(std::make_shared<Widget>(),   // 没有潜在的
              computePriority());            // 资源泄漏
```

运行时，`std::make_shared` 和 `computePriority` 二者必有一个先被调用。如果是 `std::make_shared` 先被调用，那么指向动态分配 `Widget` 的裸指针会在 `computePriority` 被调用之前就安全地存入返回的 `std::shared_ptr`。如果 `computePriority` 随后抛出异常，`std::shared_ptr` 的析构函数会确保它拥有的 `Widget` 被销毁。而如果 `computePriority` 先被调用并抛出异常，`std::make_shared` 就不会被调用，于是也就没有动态分配的 `Widget` 需要操心。

如果把 `std::shared_ptr` 和 `std::make_shared` 换成 `std::unique_ptr` 和 `std::make_unique`，完全相同的推理仍然成立。因此，在编写异常安全的代码时，用 `std::make_unique` 代替 `new` 与用 `std::make_shared` 同样重要。

`std::make_shared` 的一个特殊之处（与直接使用 `new` 相比）是效率更高。使用 `std::make_shared` 能让编译器生成更小、更快的代码，并使用更精简的数据结构。考虑下面这种直接使用 `new` 的写法：

```cpp
std::shared_ptr<Widget> spw(new Widget);
```

很明显，这段代码涉及一次内存分配，但它实际上执行了两次。条款 19 解释说，每个 `std::shared_ptr` 都指向一个控制块（control block），其中包含（除其他信息外）所指对象的引用计数。这个控制块的内存是在 `std::shared_ptr` 构造函数中分配的。于是，直接使用 `new` 需要为 `Widget` 分配一次内存，再为控制块分配一次内存。

如果改用 `std::make_shared`，

```cpp
auto spw = std::make_shared<Widget>();
```

一次分配就够了。这是因为 `std::make_shared` 只分配一整块内存，同时容纳 `Widget` 对象和控制块。这项优化减小了程序的静态体积，因为代码里只有一个内存分配调用；它也提升了可执行代码的速度，因为内存只分配一次。此外，使用 `std::make_shared` 还免去了控制块中某些簿记信息的需求，从而有可能减少程序的内存总占用。

对 `std::make_shared` 的效率分析同样适用于 `std::allocate_shared`，所以 `std::make_shared` 的性能优势也延伸到那个函数上。

优先使用 `make` 函数而非直接使用 `new` 的理由很充分。然而，尽管它们有软件工程、异常安全性和效率上的优势，本条的指导是*优先*使用 `make` 函数，而不是*只*依赖它们。这是因为在某些情况下，它们不能被使用，也不该被使用。

例如，所有 `make` 函数都不允许指定自定义删除器（见条款 18 和条款 19），但 `std::unique_ptr` 和 `std::shared_ptr` 都有可以做这件事的构造函数。给定一个用于 `Widget` 的自定义删除器，

```cpp
auto widgetDeleter = [](Widget* pw) { … };
```

用 `new` 创建使用它的智能指针是直截了当的：

```cpp
std::unique_ptr<Widget, decltype(widgetDeleter)>
    upw(new Widget, widgetDeleter);
std::shared_ptr<Widget> spw(new Widget, widgetDeleter);
```

用 `make` 函数没有办法做到同样的事。

`make` 函数的第二个局限源自其实现的一个语法细节。条款 7 解释说，创建一个类型时，如果该类型的构造函数既有带 `std::initializer_list` 形参的重载，也有不带它的重载，那么用花括号创建对象会优先选用 `std::initializer_list` 构造函数，而用圆括号创建对象则调用不带 `std::initializer_list` 的构造函数。`make` 函数把形参完美转发给对象的构造函数，但转发时用的是圆括号还是花括号？对某些类型来说，这个问题的答案差别很大。例如，在下面这些调用中，

```cpp
auto upv = std::make_unique<std::vector<int>>(10, 20);
auto spv = std::make_shared<std::vector<int>>(10, 20);
```

得到的智能指针指向的是含 10 个元素、每个元素值为 20 的 `std::vector`，还是含两个元素、值分别为 10 和 20 的 `std::vector`？又或者结果是不确定的？

好消息是，结果并非不确定：两个调用都创建了大小为 10、所有元素值均为 20 的 `std::vector`。这说明在 `make` 函数内部，完美转发的代码用的是圆括号，而不是花括号。坏消息是，如果你想用花括号初始化器构造所指对象，就必须直接使用 `new`。用 `make` 函数需要能够完美转发一个花括号初始化器，但正如条款 30 所解释的，花括号初始化器无法被完美转发。不过，条款 30 也给出了一种变通办法：利用 `auto` 的类型推导，从花括号初始化器创建一个 `std::initializer_list` 对象（见条款 2），再把这个由 `auto` 创建的对象传给 `make` 函数：

```cpp
// 创建 std::initializer_list
auto initList = { 10, 20 };
// 使用 std::initializer_list 构造函数创建 std::vector
auto spv = std::make_shared<std::vector<int>>(initList);
```

对 `std::unique_ptr` 而言，这两种情形（自定义删除器和花括号初始化器）是它的 `make` 函数唯一有问题的场景。对 `std::shared_ptr` 及其 `make` 函数来说，还有另外两种。两者都是边角情形，但有些开发者就生活在边缘，你说不定就是其中之一。有些类定义了自己的 `operator new` 和 `operator delete` 版本。这些函数的存在意味着，用于这类类型对象的全局内存分配与释放例程并不合适。类专属的例程通常只被设计来分配和释放大小恰好等于该类对象的内存块，例如类 `Widget` 的 `operator new` 和 `operator delete` 常常只被设计来处理大小为 `sizeof(Widget)` 的内存块的分配和释放。这样的例程与 `std::shared_ptr` 对自定义分配（通过 `std::allocate_shared`）和自定义释放（通过自定义删除器）的支持并不匹配，因为 `std::allocate_shared` 请求的内存大小并不是动态分配对象的大小，而是该对象的大小*再加上*一个控制块的大小。因此，用 `make` 函数创建带有类专属 `operator new` 和 `operator delete` 的类型的对象，通常不是个好主意。

`std::make_shared` 相对于直接使用 `new` 的体积和速度优势，源于 `std::shared_ptr` 的控制块与被管理对象被放在同一块内存里。当该对象的引用计数降为零时，对象被销毁（即其析构函数被调用）。然而，它占用的内存要等到控制块也被销毁之后才能释放，因为同一块动态分配的内存里同时装着这两者。

正如我提到的，控制块中除了引用计数本身，还含有其他簿记信息。引用计数记录有多少个 `std::shared_ptr` 指向该控制块，但控制块里还有第二个引用计数，它统计有多少个 `std::weak_ptr` 指向该控制块。这第二个引用计数称为弱计数（weak count）。⁴ 当 `std::weak_ptr` 检查自己是否已过期时（见条款 19），它检查的是自己所指向的控制块中的引用计数（而不是弱计数）。如果引用计数为零（即所指对象已没有任何 `std::shared_ptr` 指向它，因而已被销毁），那么该 `std::weak_ptr` 就已过期。否则就没有过期。

> ⁴ 实践中，弱计数的值并不总等于指向该控制块的 `std::weak_ptr` 个数，因为库实现者找到了把额外信息塞进弱计数的办法，以便生成更好的代码。就本条而言，我们忽略这一点，假定弱计数的值就是指向该控制块的 `std::weak_ptr` 个数。

只要还有 `std::weak_ptr` 指向某个控制块（即弱计数大于零），该控制块就必须继续存在。而只要控制块存在，包含它的那块内存就必须保持已分配状态。于是，由 `std::shared_ptr` 的 `make` 函数分配的内存，要等到最后一个指向它的 `std::shared_ptr` *和*最后一个指向它的 `std::weak_ptr` 都被销毁之后，才能被释放。

如果对象类型相当大，而最后一个 `std::shared_ptr` 被销毁到最后一个 `std::weak_ptr` 被销毁之间又隔了很久，那么对象的销毁时刻与其占用内存的释放时刻之间就会出现延迟：

```cpp
class ReallyBigType { … };

auto pBigObj =                          // 通过
    std::make_shared<ReallyBigType>();  // std::make_shared
                                        // 创建超大对象
…  // 创建指向该大对象的 std::shared_ptr 和 std::weak_ptr，
   // 并用它们操作这个对象
…  // 指向该对象的最后一个 std::shared_ptr 在此销毁，
   // 但指向它的 std::weak_ptr 仍然存在
…  // 在此期间，大对象原先占用的内存仍处于已分配状态
…  // 指向该对象的最后一个 std::weak_ptr 在此销毁；
   // 控制块和对象的内存被释放
```

如果直接使用 `new`，`ReallyBigType` 对象的内存可以在最后一个指向它的 `std::shared_ptr` 被销毁时立刻释放：

```cpp
class ReallyBigType { … };              // 同前
std::shared_ptr<ReallyBigType> pBigObj(new ReallyBigType);
                                        // 通过 new 创建
                                        // 超大对象
…  // 同前，创建指向该对象的 std::shared_ptr 和 std::weak_ptr，
   // 并用它们操作这个对象
…  // 指向该对象的最后一个 std::shared_ptr 在此销毁，
   // 但指向它的 std::weak_ptr 仍然存在；
   // 对象的内存被释放
…  // 在此期间，只有控制块的内存仍处于已分配状态
…  // 指向该对象的最后一个 std::weak_ptr 在此销毁；
   // 控制块的内存被释放
```

如果你发现自己处于无法使用或不适合使用 `std::make_shared` 的境况，你会希望保护自己免于我们先前见过的那类异常安全问题。最好的做法是：直接使用 `new` 时，确保在一条不做其他任何事的语句里，立刻把结果传给智能指针的构造函数。这样就能阻止编译器生成这样的代码：在 `new` 的使用与「管理 `new` 出来对象的智能指针的构造函数调用」之间抛出异常。

举例来说，考虑对先前考察过的 `processWidget` 那次异常不安全调用略作修改。这次我们指定一个自定义删除器：

```cpp
void processWidget(std::shared_ptr<Widget> spw,  // 同前
                   int priority);
void cusDel(Widget *ptr);                        // 自定义
                                                 // 删除器
```

下面是那次异常不安全的调用：

```cpp
processWidget(                                  // 同前，
    std::shared_ptr<Widget>(new Widget, cusDel), // 潜在的
    computePriority()                            // 资源
);                                               // 泄漏！
```

回想一下：如果 `computePriority` 在 `"new Widget"` 之后、`std::shared_ptr` 构造函数之前被调用，而 `computePriority` 又抛出了异常，那么动态分配的 `Widget` 就会泄漏。

这里因为用了自定义删除器，无法使用 `std::make_shared`，所以避免问题的办法是把 `Widget` 的分配和 `std::shared_ptr` 的构造放进一条独立的语句，再用得到的 `std::shared_ptr` 调用 `processWidget`。下面给出这项技巧的要点；不过，稍后我们就会看到，还可以对它略作调整以提升性能：

```cpp
std::shared_ptr<Widget> spw(new Widget, cusDel);

processWidget(spw, computePriority());          // 正确，但不是
                                                // 最优；见下文
```

这样做是有效的，因为 `std::shared_ptr` 会接管传给其构造函数的裸指针的所有权，即使该构造函数抛出异常也是如此。在这个例子里，如果 `spw` 的构造函数抛出异常（例如因为无法为控制块分配动态内存），仍然保证会对 `"new Widget"` 产生的指针调用 `cusDel`。

小小的性能瑕疵在于：在异常不安全的调用中，我们传给 `processWidget` 的是一个右值（rvalue），

```cpp
processWidget(
    std::shared_ptr<Widget>(new Widget, cusDel),  // 实参是右值
    computePriority()
);
```

而在异常安全的调用中，我们传的是左值（lvalue）：

```cpp
processWidget(spw, computePriority());       // 实参是左值
```

因为 `processWidget` 的 `std::shared_ptr` 形参是按值传递的，所以从右值构造只需一次移动，而从左值构造需要一次拷贝。对 `std::shared_ptr` 来说，这个差别可能很显著，因为拷贝一个 `std::shared_ptr` 需要原子地递增其引用计数，而移动一个 `std::shared_ptr` 完全不需要操作引用计数。要让异常安全的代码达到异常不安全代码的性能水平，我们需要对 `spw` 施加 `std::move`，把它变成右值（见条款 23）：

```cpp
processWidget(std::move(spw),                // 既高效
              computePriority());            // 又异常安全
```

这很有意思，也值得了解，但通常无关紧要，因为你很少会有理由不用 `make` 函数。除非你有充分的理由不这么做，否则就该使用 `make` 函数。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 与直接使用 `new` 相比，`make` 函数消除了源码重复、提高了异常安全性，并且（对 `std::make_shared` 和 `std::allocate_shared` 而言）生成更小、更快的代码。
    - 不宜使用 `make` 函数的情形包括：需要指定自定义删除器，以及希望传入花括号初始化器。
    - 对 `std::shared_ptr` 而言，`make` 函数可能不明智的其他情形还包括：(1) 带有自定义内存管理的类；(2) 存在内存顾虑、对象非常大，且 `std::weak_ptr` 的生存期长于对应 `std::shared_ptr` 的系统。
