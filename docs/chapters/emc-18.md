# 条款 18　使用 std::unique_ptr 管理独占所有权的资源 {#emc-18}

<div class="chap-en">卷二《Effective Modern C++》 · 第 4 章 智能指针 · Item 18</div>
<div class="chap-meta"><span>约 2631 字</span><span>阅读约 6 分钟</span><span>8 个代码块</span></div>

!!! abstract "本条要点"
    当你需要一个智能指针时，`std::unique_ptr` 通常是手边最该拿起的那个：它体现了独占所有权（exclusive ownership）语义，只可移动（move-only）、不可拷贝，默认大小与原始指针相同，大多数操作执行的指令也完全相同。它默认用 `delete` 销毁资源，但也可以在构造时指定自定义删除器（custom deleter）；函数指针和有状态的删除器会让它变大，无捕获的 lambda 则不会。它还有单对象与数组两种形式，并且能轻松、高效地转换为 `std::shared_ptr`，这正是它适合充当工厂函数返回类型的关键原因。

当你需要一个智能指针时，`std::unique_ptr` 通常应当是手边最近的那个。可以合理地认为，默认情况下 `std::unique_ptr` 与原始指针大小相同，并且对于大多数操作（包括解引用），它们执行的指令完全相同。这意味着，即使在内存和时钟周期都很紧张的情况下，你也可以使用它们。如果原始指针对你来说足够小、足够快，那么 `std::unique_ptr` 几乎肯定也是如此。

`std::unique_ptr` 体现了独占所有权语义。非空的 `std::unique_ptr` 总是拥有它所指向的东西。移动一个 `std::unique_ptr` 会把所有权从源指针转移给目标指针。（源指针被置为空。）拷贝 `std::unique_ptr` 是不允许的，因为如果你能拷贝一个 `std::unique_ptr`，最终就会有两个 `std::unique_ptr` 指向同一资源，而每一个都以为自己拥有（因而应当销毁）该资源。因此，`std::unique_ptr` 是只可移动的类型。销毁时，非空的 `std::unique_ptr` 会销毁其资源。默认情况下，资源的销毁是通过对 `std::unique_ptr` 内部的原始指针施加 `delete` 来完成的。

`std::unique_ptr` 的一个常见用途，是作为工厂函数的返回类型，用来返回某个继承体系中的对象。假设我们有一个表示各类投资（例如股票、债券、房地产等）的继承体系，其基类是 `Investment`。

```cpp
class Investment { … };

class Stock:
    public Investment { … };

class Bond:
    public Investment { … };

class RealEstate:
    public Investment { … };
```

为这样的继承体系编写的工厂函数通常会在堆上分配一个对象并返回指向它的指针，由调用者负责在不再需要该对象时删除它。这与 `std::unique_ptr` 完美契合，因为调用者获得了对工厂所返回资源的责任（即对该资源的独占所有权），而 `std::unique_ptr` 在自身被销毁时会自动删除它所指向的东西。`Investment` 继承体系的工厂函数可以这样声明：

```cpp
template<typename... Ts>          // 返回 std::unique_ptr，
std::unique_ptr<Investment>       // 指向一个由给定实参
makeInvestment(Ts&&... params);   // 创建的对象
```

调用者可以像下面这样，在单个作用域内使用返回的 `std::unique_ptr`，

```cpp
{
    …
    auto pInvestment =               // pInvestment 的类型是
        makeInvestment( arguments ); // std::unique_ptr<Investment>
    …
}                                    // 销毁 *pInvestment
```

但他们也可以在所有权迁移的场景中使用它，例如：工厂返回的 `std::unique_ptr` 被移入某个容器，容器元素随后被移入某个对象的数据成员，而那个对象之后被销毁。当这种情况发生时，该对象的 `std::unique_ptr` 数据成员也会被销毁，而它的销毁将导致工厂返回的资源被销毁。如果所有权链条因异常或其他非常规控制流（例如函数提前返回，或从循环中 `break`）而中断，那么拥有被管理资源的那个 `std::unique_ptr` 最终会调用其析构函数¹，它当时管理的资源也就随之被销毁。

> ¹ 这条规则有少数例外，大多源于程序异常终止。如果异常从一个线程的主函数（例如程序初始线程的 `main`）中传播出去，或者违反了 `noexcept` 规范（见条款 14），局部对象可能不会被销毁；而如果调用了 `std::abort` 或某个退出函数（即 `std::_Exit`、`std::exit` 或 `std::quick_exit`），它们则肯定不会被执行析构。

默认情况下，这种销毁通过 `delete` 完成；不过，在构造时，`std::unique_ptr` 对象可以配置为使用自定义删除器：即在该资源需要销毁时被调用的任意函数（或函数对象，包括由 lambda 表达式产生的那些）。如果 `makeInvestment` 创建的对象不应被直接 `delete`，而应先写一条日志记录，那么 `makeInvestment` 可以像下面这样实现。（代码之后有解释，所以即使看到某些动机不那么明显的东西，也不必担心。）

```cpp
auto delInvmt = [](Investment* pInvestment)      // 自定义
{                                                // 删除器
    makeLogEntry(pInvestment);                   // （一个 lambda
    delete pInvestment;                          // 表达式）
};

template<typename... Ts>                         // 修改后的
std::unique_ptr<Investment, decltype(delInvmt)>  // 返回类型
makeInvestment(Ts&&... params)
{
    std::unique_ptr<Investment, decltype(delInvmt)>  // 待返回的
        pInv(nullptr, delInvmt);                     // 指针

    if ( /* 应创建一个 Stock 对象 */ )
    {
        pInv.reset(new Stock(std::forward<Ts>(params)...));
    }
    else if ( /* 应创建一个 Bond 对象 */ )
    {
        pInv.reset(new Bond(std::forward<Ts>(params)...));
    }
    else if ( /* 应创建一个 RealEstate 对象 */ )
    {
        pInv.reset(new RealEstate(std::forward<Ts>(params)...));
    }
    return pInv;
}
```

稍后我会解释这是怎么工作的，不过先来看看，如果你是调用者，事情是什么样子。假定你把 `makeInvestment` 调用的结果存进一个 `auto` 变量，你会无忧无虑地徜徉，全然不知你正在使用的资源在销毁时需要特殊处理。事实上，你简直是在幸福中沐浴，因为使用 `std::unique_ptr` 意味着你不必操心资源该在何时销毁，更不必确保销毁在程序经过的每条路径上都恰好发生一次。所有这些事都由 `std::unique_ptr` 自动照料。从客户端的角度看，`makeInvestment` 的接口实在讨人喜欢。

实现也相当漂亮，只要理解了下面几点：

- `delInvmt` 是 `makeInvestment` 返回对象的自定义删除器。所有自定义删除函数都接受一个指向待销毁对象的原始指针，然后做销毁该对象所需的事情。在这个例子里，动作就是调用 `makeLogEntry`，然后施加 `delete`。用 lambda 表达式创建 `delInvmt` 很方便，但正如我们马上会看到的那样，它也比写一个常规函数更高效。

- 当要使用自定义删除器时，必须把它的类型指定为 `std::unique_ptr` 的第二个类型实参。在这里，那就是 `delInvmt` 的类型，也正因如此，`makeInvestment` 的返回类型是 `std::unique_ptr<Investment, decltype(delInvmt)>`。（关于 `decltype` 的信息，见条款 3。）

- `makeInvestment` 的基本策略是创建一个空的 `std::unique_ptr`，让它指向恰当类型的对象，然后返回它。为了把自定义删除器 `delInvmt` 与 `pInv` 关联起来，我们把它作为第二个构造函数实参传进去。

- 试图把一个原始指针（例如来自 `new` 的）赋给 `std::unique_ptr` 无法通过编译，因为那会构成从原始指针到智能指针的隐式转换。这类隐式转换可能出问题，所以 C++11 的智能指针禁止它们。这正是要用 `reset` 让 `pInv` 接管经 `new` 创建的对象的所有权的原因。

- 每用一次 `new`，我们就用 `std::forward` 把传给 `makeInvestment` 的实参完美转发（见条款 25）。这样一来，调用者提供的全部信息都能为被创建对象的构造函数所用。

- 自定义删除器的形参类型是 `Investment*`。无论 `makeInvestment` 内部实际创建的是哪种类型的对象（即 `Stock`、`Bond` 或 `RealEstate`），它最终都会在 lambda 表达式内部作为一个 `Investment*` 对象被 `delete`。这意味着我们将通过基类指针删除派生类对象。要做到这一点，基类 `Investment` 必须有一个虚析构函数：

```cpp
class Investment {
public:
    …                      // 至关紧要的
    virtual ~Investment(); // 设计
    …                      // 组成部分！
};
```

在 C++14 中，函数返回类型推导（见条款 3）的存在，意味着 `makeInvestment` 可以用这种更简单、封装更好的方式实现：

```cpp
template<typename... Ts>
auto makeInvestment(Ts&&... params)               // C++14
{
    auto delInvmt = [](Investment* pInvestment)   // 现在位于
    {                                             // make-
        makeLogEntry(pInvestment);                // Investment
        delete pInvestment;                       // 内部
    };

    std::unique_ptr<Investment, decltype(delInvmt)>  // 和
        pInv(nullptr, delInvmt);                     // 之前一样

    if ( … )                                         // 和之前一样
    {
        pInv.reset(new Stock(std::forward<Ts>(params)...));
    }
    else if ( … )                                    // 和之前一样
    {
        pInv.reset(new Bond(std::forward<Ts>(params)...));
    }
    else if ( … )                                    // 和之前一样
    {
        pInv.reset(new RealEstate(std::forward<Ts>(params)...));
    }
    return pInv;                                     // 和之前一样
}
```

我前面说过，在使用默认删除器（即 `delete`）时，你可以合理地认为 `std::unique_ptr` 对象与原始指针大小相同。一旦自定义删除器登场，情况可能就不再如此。函数指针类型的删除器通常会使 `std::unique_ptr` 的大小从一个字长增长到两个字长。对于函数对象类型的删除器，大小的变化取决于该函数对象存储了多少状态。无状态的函数对象（例如来自没有捕获的 lambda 表达式）不会带来任何大小上的损失，这意味着：当某个自定义删除器既可以实现为函数、也可以实现为无捕获的 lambda 表达式时，lambda 更可取：

```cpp
auto delInvmt1 = [](Investment* pInvestment)      // 自定义
{                                                 // 删除器，
    makeLogEntry(pInvestment);                    // 作为
    delete pInvestment;                           // 无状态
};                                                // lambda

template<typename... Ts>                          // 返回类型的
std::unique_ptr<Investment, decltype(delInvmt1)>  // 大小是
makeInvestment(Ts&&... args);                     // Investment*

void delInvmt2(Investment* pInvestment)           // 自定义
{                                                 // 删除器，
    makeLogEntry(pInvestment);                    // 作为函数
    delete pInvestment;
}

template<typename... Ts>                          // 返回类型的大小
std::unique_ptr<Investment,                       // 是 Investment*
void (*)(Investment*)>                            // 再加上至少一个
makeInvestment(Ts&&... params);                   // 函数指针的大小！
```

携带大量状态的函数对象删除器可能使 `std::unique_ptr` 对象变得相当大。如果你发现某个自定义删除器让你的 `std::unique_ptr` 大得无法接受，那你大概需要改变设计。工厂函数并不是 `std::unique_ptr` 唯一常见的用例。它在实现 Pimpl 惯用法（Pimpl Idiom）方面甚至更受欢迎。相关的代码并不复杂，但在某些情况下也不那么直截了当，所以我请你去看条款 22，那里专门讨论这个主题。

`std::unique_ptr` 有两种形式，一种用于单个对象（`std::unique_ptr<T>`），一种用于数组（`std::unique_ptr<T[]>`）。因此，`std::unique_ptr` 指向的到底是什么实体，从来不会有歧义。`std::unique_ptr` 的 API 被设计成与你在用的那种形式相匹配。例如，单对象形式没有下标运算符（`operator[]`），而数组形式则没有解引用运算符（`operator*` 和 `operator->`）。

数组版的 `std::unique_ptr` 的存在，对你来说应当只有智力上的趣味，因为 `std::array`、`std::vector` 和 `std::string` 几乎总是比原始数组更好的数据结构选择。我能想到的、`std::unique_ptr<T[]>` 还说得过去的唯一情形，大概就是你正在使用一个类 C 的 API，它返回一个指向堆数组的原始指针，而你打算接管其所有权。

`std::unique_ptr` 是 C++11 中表达独占所有权的方式，但它最吸引人的特性之一是，它可以轻松、高效地转换为 `std::shared_ptr`：

```cpp
std::shared_ptr<Investment> sp =   // 把 std::unique_ptr
    makeInvestment( arguments );   // 转换为 std::shared_ptr
```

这正是 `std::unique_ptr` 如此适合作为工厂函数返回类型的关键原因之一。工厂函数无法知道调用者是想对自己返回的对象使用独占所有权语义，还是共享所有权（即 `std::shared_ptr`）会更合适。通过返回 `std::unique_ptr`，工厂为调用者提供了最高效的智能指针，同时又不妨碍调用者把它换成更灵活的那位兄弟。（关于 `std::shared_ptr` 的信息，请继续看条款 19。）

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `std::unique_ptr` 是一个小巧、快速、只可移动的智能指针，用于管理具有独占所有权语义的资源。
    - 默认情况下，资源的销毁通过 `delete` 完成，但也可以指定自定义删除器。有状态的删除器和函数指针形式的删除器会增大 `std::unique_ptr` 对象的大小。
    - 把 `std::unique_ptr` 转换为 `std::shared_ptr` 很容易。
