# 条款 23　理解 std::move 与 std::forward {#emc-23}

<div class="chap-en">卷二《Effective Modern C++》 · 第 5 章 右值引用、移动语义与完美转发 · Item 23</div>
<div class="chap-meta"><span>约 2444 字</span><span>阅读约 6 分钟</span><span>10 个代码块</span></div>

!!! abstract "本条要点"
    `std::move` 与 `std::forward` 都不是「运行期动作」，它们只是执行类型转换的函数模板：`std::move` 无条件把实参转换成右值，`std::forward` 只在实参本身是用右值初始化时才转换。理解这一点，就能明白 `std::move` 对 `const` 对象只会招来一次拷贝，也能明白为什么转发场景必须用 `std::forward` 而不是 `std::move`。

从「它们不做什么」入手来理解 `std::move` 与 `std::forward`，会很有帮助。`std::move` 不移动任何东西。`std::forward` 不转发任何东西。在运行期，二者什么都不做。它们不生成任何可执行代码。一个字节都不生成。

`std::move` 与 `std::forward` 不过是执行类型转换（cast）的函数（实际上是函数模板）。`std::move` 无条件地把它的实参转换成右值，而 `std::forward` 只在某个特定条件满足时才执行这个转换。仅此而已。这个解释会引出一连串新问题，但从根本上说，这就是全部答案。

为了让这个说法更具体，下面给出 C++11 中 `std::move` 的一个示例实现。它并不完全符合标准中的细节，但已经非常接近。

```cpp
template<typename T>                            // 位于命名空间 std 中
typename remove_reference<T>::type&&
move(T&& param)
{
    using ReturnType =                          // 别名声明；
        typename remove_reference<T>::type&&;   // 见条款 9
    return static_cast<ReturnType>(param);
}
```

我为你标出了代码中的两部分。一部分是函数名，因为返回类型的写法相当杂乱，我不想让你在喧闹中迷失方向。另一部分是构成函数本质的那次类型转换。如你所见，`std::move` 接受一个对象的引用（确切地说，是一个万能引用（universal reference）——见条款 24），并返回同一个对象的引用。

函数返回类型中的「`&&`」部分意味着 `std::move` 返回的是右值引用（rvalue reference），但是，正如条款 28 所解释的，如果类型 `T` 恰好是左值引用，那么 `T&&` 就会变成左值引用。为防止这种情况，类型特征（type trait，见条款 9）`std::remove_reference` 被施加于 `T`，从而确保「`&&`」加在一个不是引用的类型上。这保证了 `std::move` 确实返回右值引用，而这一点很重要，因为从函数返回的右值引用是右值。于是，`std::move` 把它的实参转换成右值，它所做的就只有这些。

顺带说一句，在 C++14 中实现 `std::move` 可以更省事。得益于函数返回类型推导（function return type deduction，见条款 3）以及标准库的别名模板（alias template）`std::remove_reference_t`（见条款 9），`std::move` 可以这样写：

```cpp
template<typename T>                            // C++14；仍位于
decltype(auto) move(T&& param)                  // 命名空间 std 中
{
    using ReturnType = remove_reference_t<T>&&;
    return static_cast<ReturnType>(param);
}
```

看着更舒服了吧？

因为 `std::move` 除了把实参转换成右值之外什么都不做，所以曾有人建议，更好的名字也许是 `rvalue_cast` 之类。不管怎样，我们拥有的名字是 `std::move`，所以要记住 `std::move` 做什么、不做什么。它做转换。它不做移动。

当然，右值是移动的候选者，所以对一个对象施加 `std::move` 就是告诉编译器，这个对象可以被移动。这就是 `std::move` 得名如此的原因：便于指认那些可能被移动的对象。

实际上，右值只是*通常*才是移动的候选者。假设你正在写一个表示注解的类。这个类的构造函数接受一个包含注解内容的 `std::string` 形参，并把该形参拷贝到一个数据成员。满怀着条款 41 的信息，你声明了一个按值传递的形参：

```cpp
class Annotation {
public:
    explicit Annotation(std::string text);  // 形参将被拷贝，
    …                                       // 所以按条款 41，
};                                          // 按值传递
```

但 `Annotation` 的构造函数只需要读取 `text` 的值。它不需要修改它。依照「只要可能就用 `const`」这一由来已久的传统，你修改了声明，让 `text` 成为 `const`：

```cpp
class Annotation {
public:
    explicit Annotation(const std::string text)
    …
};
```

为了避免在把 `text` 拷贝到数据成员时付出拷贝操作的代价，你忠于条款 41 的建议，对 `text` 施加 `std::move`，从而产生一个右值：

```cpp
class Annotation {
public:
    explicit Annotation(const std::string text)
    : value(std::move(text))    // 把 text「移动」到 value；
    { … }                       // 这段代码并不像看上去那样！
    …
private:
    std::string value;
};
```

这段代码能编译。这段代码能链接。这段代码能运行。这段代码把数据成员 `value` 设置为 `text` 的内容。这段代码与你的构想之完美实现之间，唯一的差别在于：`text` 并没有被移动进 `value`，它被**拷贝**了。`text` 确实被 `std::move` 转换成了右值，但 `text` 被声明为 `const std::string`，所以在转换之前，`text` 是一个左值 `const std::string`，转换的结果是一个右值 `const std::string`，而自始至终，`const` 属性都保留着。

想想这在编译器必须确定该调用哪个 `std::string` 构造函数时会造成什么影响。有两种可能：

```cpp
class string {                      // std::string 实际上是
public:                             // std::basic_string<char> 的 typedef
    …
    string(const string& rhs);      // 拷贝构造函数
    string(string&& rhs);           // 移动构造函数
    …
};
```

在 `Annotation` 构造函数的成员初始化列表中，`std::move(text)` 的结果是一个类型为 `const std::string` 的右值。这个右值不能传给 `std::string` 的移动构造函数，因为移动构造函数接受的是指向非 `const` `std::string` 的右值引用。然而，这个右值可以传给拷贝构造函数，因为指向 `const` 的左值引用允许绑定到 `const` 右值。因此，成员初始化调用的是 `std::string` 的**拷贝**构造函数，即便 `text` 已经被转换成右值！这样的行为对于维持 `const` 正确性至关重要。把一个值移出某个对象通常会修改该对象，所以语言不应该允许 `const` 对象被传给可能修改它们的函数（例如移动构造函数）。

从这个例子可以得出两条教训。第一，如果你想能够从一个对象移动，就不要把它声明为 `const`。对 `const` 对象的移动请求会被悄悄转换成拷贝操作。第二，`std::move` 不仅实际上不移动任何东西，它甚至不保证它转换的对象可以被移动。对于施加 `std::move` 于一个对象所得的结果，你唯一能确定的是：它是一个右值。

`std::forward` 的情形与 `std::move` 类似，但 `std::move` 是*无条件地*把实参转换成右值，而 `std::forward` 只在特定条件下才这样做。`std::forward` 是一次*有条件*的转换。要理解它何时转换、何时不转换，回想一下 `std::forward` 的典型用法。最常见的场景是一个接受万能引用形参、并要把该形参传给另一个函数的函数模板：

```cpp
void process(const Widget& lvalArg);        // 处理左值
void process(Widget&& rvalArg);             // 处理右值

template<typename T>                        // 把 param 转发给
void logAndProcess(T&& param)               // process 的模板
{
    auto now =                              // 获取当前时间
        std::chrono::system_clock::now();
    makeLogEntry("Calling 'process'", now);
    process(std::forward<T>(param));
}
```

考虑对 `logAndProcess` 的两次调用，一次传入左值，另一次传入右值：

```cpp
Widget w;

logAndProcess(w);               // 以左值调用
logAndProcess(std::move(w));    // 以右值调用
```

在 `logAndProcess` 内部，形参 `param` 被传给函数 `process`。`process` 针对左值和右值都有重载。当我们以左值调用 `logAndProcess` 时，自然期望这个左值作为左值被转发给 `process`；而当我们以右值调用 `logAndProcess` 时，期望调用的是 `process` 的右值重载。

但是 `param` 和所有函数形参一样，是一个左值。因此 `logAndProcess` 内每一次对 `process` 的调用都想要调用 `process` 的左值重载。为阻止这一点，我们需要一种机制：当且仅当初始化 `param` 的那个实参——即传给 `logAndProcess` 的实参——是右值时，才把 `param` 转换成右值。这正是 `std::forward` 所做的事。这就是为什么 `std::forward` 是一次*有条件*的转换：只有当它的实参是用右值初始化时，它才转换成右值。

你也许会纳闷，`std::forward` 怎么能知道它的实参是不是用右值初始化的。例如在上面的代码中，`std::forward` 如何分辨 `param` 是用左值还是右值初始化的？简短的答案是：这一信息被编码在 `logAndProcess` 的模板形参 `T` 里。该形参被传给 `std::forward`，由它恢复出被编码的信息。至于具体如何做到，请查阅条款 28。

既然 `std::move` 和 `std::forward` 归根结底都是类型转换，唯一的区别是 `std::move` 总是转换，而 `std::forward` 只是有时转换，那么你可能会问：我们能不能干脆不要 `std::move`，处处都用 `std::forward`？从纯技术的角度看，答案是肯定的：`std::forward` 什么都能干。`std::move` 并非必需。当然，这两个函数其实都不是必需的，因为我们可以在各处直接写类型转换，但我希望我们都会同意，那样做实在……恶心。

`std::move` 的吸引力在于方便、出错的可能性更低、表达更清晰。设想一个类，我们想记录移动构造函数被调用了多少次。只需要一个在移动构造过程中自增的 `static` 计数器就够了。假设该类的非静态数据只有一个 `std::string`，下面是（即使用 `std::move` 的）常规实现方式：

```cpp
class Widget {
public:
    Widget(Widget&& rhs)
    : s(std::move(rhs.s))
    { ++moveCtorCalls; }
    …
private:
    static std::size_t moveCtorCalls;
    std::string s;
};
```

要用 `std::forward` 实现同样的行为，代码会是这样：

```cpp
class Widget {
public:
    Widget(Widget&& rhs)                    // 非惯常、
    : s(std::forward<std::string>(rhs.s))   // 不可取的
    { ++moveCtorCalls; }                    // 实现方式
    …
};
```

首先注意，`std::move` 只需要一个函数实参（`rhs.s`），而 `std::forward` 既需要函数实参（`rhs.s`），又需要一个模板类型实参（`std::string`）。其次注意，我们传给 `std::forward` 的类型应当是非引用类型，因为那是「所传实参是右值」这一信息的编码惯例（见条款 28）。合起来看，这意味着 `std::move` 比 `std::forward` 少打一些字，并且省去了我们传递一个用来编码「所传实参是右值」的类型实参的麻烦。它还消除了传错类型的可能（例如传 `std::string&`，那会导致数据成员 `s` 被拷贝构造而不是移动构造）。

更重要的是，使用 `std::move` 传达的是无条件转换成右值，而使用 `std::forward` 表明的是只对已绑定右值的引用做右值转换。这是两种截然不同的动作。前者通常是在为一个移动做准备，而后者只是把一个对象传递——转发——给另一个函数，并保留它原本的左值性或右值性。因为这些动作如此不同，所以我们有两个不同的函数（以及函数名）来区分它们，这是件好事。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `std::move` 执行的是无条件转换成右值。就其本身而言，它不移动任何东西。
    - `std::forward` 只有当实参绑定到右值时，才把该实参转换成右值。
    - `std::move` 与 `std::forward` 在运行期都不做任何事。
