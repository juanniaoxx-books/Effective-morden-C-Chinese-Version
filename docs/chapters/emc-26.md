# 条款 26　避免对万能引用进行重载 {#emc-26}

<div class="chap-en">卷二《Effective Modern C++》 · 第 5 章 右值引用、移动语义与完美转发 · Item 26</div>
<div class="chap-meta"><span>约 2772 字</span><span>阅读约 6 分钟</span><span>13 个代码块</span></div>

!!! abstract "本条要点"
    把万能引用（universal reference）和重载放在一起，几乎总会出事：万能引用重载对几乎任何类型的实参都能推导出精确匹配，于是它被调用的频率远超编写者的预期。本条用 `logAndAdd` 与 `Person` 两个例子展示后果——`short` 索引被转发给 `std::string` 的构造函数导致编译失败，`Person` 对象之间的拷贝被完美转发构造函数劫持，派生类的拷贝与移动构造也会绕过基类对应的构造函数。结论是：只要有可能，就不要对万能引用进行重载；确实需要这样做时，条款 27 给出了替代方案。

假设你需要写一个函数，它接受一个名字作为形参，记录当前的日期和时间，然后把这个名字加入某个全局数据结构。你可能会写出类似这样的函数：

```cpp
std::multiset<std::string> names;      // 全局数据结构

void logAndAdd(const std::string& name)
{
    auto now =                          // 取得当前时间
        std::chrono::system_clock::now();
    log(now, "logAndAdd");              // 写一条日志
    names.emplace(name);                // 把名字加入全局数据结构；
}                                       // 关于 emplace 见条款 42
```

这段代码不算离谱，但效率达不到它本可以达到的水平。考虑三种可能的调用：

```cpp
std::string petName("Darla");

logAndAdd(petName);                     // 传入左值 std::string
logAndAdd(std::string("Persephone"));   // 传入右值 std::string
logAndAdd("Patty Dog");                 // 传入字符串字面量
```

第一次调用中，`logAndAdd` 的形参 `name` 绑定到变量 `petName`。在 `logAndAdd` 内部，`name` 最终被传给 `names.emplace`。由于 `name` 是左值，它被拷贝进 `names`。这个拷贝无法避免，因为传给 `logAndAdd` 的是左值（`petName`）。第二次调用中，形参 `name` 绑定到一个右值（由 `"Persephone"` 显式创建的临时 `std::string`）。`name` 本身是左值，所以它被拷贝进 `names`，但我们清楚，从原则上讲，它的值本可以被移动进 `names`。这次调用我们付出了一次拷贝的代价，而其实只需一次移动就够了。

第三次调用中，形参 `name` 再次绑定到右值，不过这次是由 `"Patty Dog"` 隐式创建的临时 `std::string`。与第二次调用一样，`name` 被拷贝进 `names`，但在这个情形里，最初传给 `logAndAdd` 的实参是字符串字面量。假如把这个字符串字面量直接传给 `emplace`，根本不需要创建临时 `std::string`。相反，`emplace` 会直接用这个字符串字面量在 `std::multiset` 内部构造 `std::string` 对象。所以第三次调用中，我们付出的是拷贝一个 `std::string` 的代价，可实际上连移动都不必付出，更不用说拷贝了。

我们可以消除第二次和第三次调用中的低效：把 `logAndAdd` 改写为接受万能引用（见条款 24），并按条款 25 的做法把这个引用 `std::forward` 给 `emplace`。结果不言自明：

```cpp
template<typename T>
void logAndAdd(T&& name)
{
    auto now = std::chrono::system_clock::now();
    log(now, "logAndAdd");
    names.emplace(std::forward<T>(name));
}

std::string petName("Darla");           // 同前
logAndAdd(petName);                     // 同前，把左值拷贝进 multiset
logAndAdd(std::string("Persephone"));   // 移动右值，而非拷贝它
logAndAdd("Patty Dog");                 // 直接在 multiset 中构造
                                        // std::string，而非拷贝
                                        // 一个临时 std::string
```

好耶，最优效率！

如果故事到此为止，我们就可以就此打住，自豪地退休了。但我还没告诉你，客户并不总能直接拿到 `logAndAdd` 所需的名字。有些客户手里只有一个索引，`logAndAdd` 用它到一张表里查出对应的名字。为了支持这类客户，`logAndAdd` 被重载：

```cpp
std::string nameFromIdx(int idx);       // 返回与 idx 对应的名字

void logAndAdd(int idx)                 // 新的重载
{
    auto now = std::chrono::system_clock::now();
    log(now, "logAndAdd");
    names.emplace(nameFromIdx(idx));
}
```

对这两个重载的调用，重载决议（overload resolution）按预期进行：

```cpp
std::string petName("Darla");           // 同前

logAndAdd(petName);                     // 同前，这些调用
logAndAdd(std::string("Persephone"));   // 全都调用
logAndAdd("Patty Dog");                 // T&& 重载
logAndAdd(22);                          // 调用 int 重载
```

其实，只有你别期望太多，重载决议才算按预期进行。假设某个客户用一个 `short` 保存索引，并把它传给 `logAndAdd`：

```cpp
short nameIdx;
…                                       // 给 nameIdx 一个值
logAndAdd(nameIdx);                     // 错误！
```

最后一行上的注释说明不了太多问题，还是让我来解释一下发生了什么。

`logAndAdd` 有两个重载。接受万能引用的那个可以把 `T` 推导为 `short`，从而形成精确匹配。接受 `int` 形参的那个重载，只能通过提升（promotion）来匹配 `short` 实参。按照常规的重载决议规则，精确匹配胜过需要提升的匹配，于是被调用的是万能引用重载。

在那个重载内部，形参 `name` 绑定到传入的那个 `short`。随后 `name` 被 `std::forward` 给 `names`（一个 `std::multiset<std::string>`）的 `emplace` 成员函数，而 `emplace` 又尽职地把它转发给 `std::string` 的构造函数。`std::string` 没有接受 `short` 的构造函数，所以在对 `logAndAdd` 的调用内部、对 `multiset::emplace` 的调用内部，那次 `std::string` 构造函数调用失败了。这一切都只因为：对于 `short` 实参，万能引用重载比 `int` 重载匹配得更好。

接受万能引用的函数是 C++ 中最贪婪的函数。它们会实例化出对几乎所有类型的实参都精确匹配的版本。（少数几种不适用的实参类型在条款 30 中描述。）这就是为什么把重载和万能引用结合起来几乎总是一个坏主意：万能引用重载会吸走远远超出重载编写者预期的实参类型。

掉进这个坑的一个简便方法，是写完美转发构造函数（perfect forwarding constructor）。对 `logAndAdd` 的例子做一点小改动，就能演示这个问题。别再写那个既能接受 `std::string`、又能接受可用于查找 `std::string` 的索引的自由函数，想象一个类 `Person`，用构造函数做同样的事：

```cpp
class Person {
public:
    template<typename T>
    explicit Person(T&& n)              // 完美转发构造函数；
    : name(std::forward<T>(n)) {}       // 初始化数据成员

    explicit Person(int idx)            // int 构造函数
    : name(nameFromIdx(idx)) {}

    …

private:
    std::string name;
};
```

和 `logAndAdd` 的情形一样，传入 `int` 以外的整型（例如 `std::size_t`、`short`、`long` 等）会调用万能引用构造函数重载而非 `int` 重载，这会导致编译失败。不过这里的问题要严重得多，因为 `Person` 中存在的重载比表面上看到的更多。条款 17 解释说，在合适的条件下，C++ 会同时生成拷贝构造函数和移动构造函数，即使类中包含一个可被实例化出拷贝或移动构造函数签名的模板化构造函数，这一点也成立。如果 `Person` 的拷贝和移动构造函数就这样被生成，`Person` 实际上会变成这样：

```cpp
class Person {
public:
    template<typename T>                // 完美转发构造函数
    explicit Person(T&& n)
    : name(std::forward<T>(n)) {}

    explicit Person(int idx);           // int 构造函数

    Person(const Person& rhs);          // 拷贝构造函数
                                        // （编译器生成）
    Person(Person&& rhs);               // 移动构造函数
    …                                   // （编译器生成）
};
```

这会导致一种行为，只有当你长年与编译器和编译器作者打交道、已经忘了做人的滋味时，才会觉得它直观：

```cpp
Person p("Nancy");

auto cloneOfP(p);                       // 用 p 创建新的 Person；
                                        // 这无法编译！
```

这里我们试图用一个 `Person` 创建另一个 `Person`，这看起来再明显不过地属于拷贝构造的情形。（`p` 是左值，所以我们可以打消任何「拷贝」是通过移动操作完成的念头。）但这段代码不会调用拷贝构造函数，它会调用完美转发构造函数。那个函数接着会试图用一个 `Person` 对象（`p`）来初始化 `Person` 的 `std::string` 数据成员。`std::string` 没有接受 `Person` 的构造函数，于是你的编译器会无奈地摊手，还可能用又长又晦涩的错误消息来惩罚你，以表达它的不满。

你也许会想：「为什么调用的是完美转发构造函数，而不是拷贝构造函数？我们明明是在用一个 `Person` 初始化另一个 `Person`！」确实如此，但编译器发誓要维护 C++ 的规则，而这里相关的规则，正是支配重载函数调用决议的那些规则。

编译器的推理如下。`cloneOfP` 正在被一个非 `const` 左值（`p`）初始化，这意味着模板化构造函数可以被实例化成接受 `Person` 类型的非 `const` 左值。这样实例化之后，`Person` 类看起来是这样：

```cpp
class Person {
public:
    explicit Person(Person& n)          // 由完美转发
    : name(std::forward<Person&>(n)) {} // 模板实例化而来

    explicit Person(int idx);           // 同前
    Person(const Person& rhs);          // 拷贝构造函数
    …                                   // （编译器生成）
};
```

在语句 `auto cloneOfP(p);` 中，`p` 既可以传给拷贝构造函数，也可以传给实例化后的模板。调用拷贝构造函数需要给 `p` 加上 `const`，以匹配拷贝构造函数形参的类型；而调用实例化后的模板不需要任何这样的添加。于是由模板生成的重载匹配得更好，编译器便做了它被设计来做的事：生成对匹配更好的那个函数的调用。因此，对 `Person` 类型的非 `const` 左值进行的「拷贝」，是由完美转发构造函数处理的，而不是拷贝构造函数。

如果我们把例子稍作改动，让被拷贝的对象是 `const`，听到的调子就完全不同了：

```cpp
const Person cp("Nancy");               // 对象现在是 const

auto cloneOfP(cp);                      // 调用拷贝构造函数！
```

因为被拷贝的对象现在是 `const`，它与拷贝构造函数所接受的形参精确匹配。模板化构造函数可以被实例化成具有相同签名的版本，

```cpp
class Person {
public:
    explicit Person(const Person& n);   // 由模板
                                        // 实例化而来

    Person(const Person& rhs);          // 拷贝构造函数
                                        // （编译器生成）
    …
};
```

但这无关紧要，因为 C++ 的重载决议规则之一规定：当模板实例化和非模板函数（即「普通」函数）对某次函数调用而言匹配程度相同时，优先选择普通函数。于是拷贝构造函数（一个普通函数）压过了签名相同的实例化模板。（如果你想知道，既然编译器可以实例化模板化构造函数来得到拷贝构造函数本该有的签名，为什么还要生成拷贝构造函数，请复习条款 17。）

当继承进入画面，完美转发构造函数与编译器生成的拷贝、移动操作之间的相互作用还会生出更多乱子。特别是派生类拷贝和移动操作的常规实现，行为会非常出人意料。请看：

```cpp
class SpecialPerson: public Person {
public:
    SpecialPerson(const SpecialPerson& rhs)     // 拷贝构造函数；调用
    : Person(rhs)                               // 基类的
    { … }                                       // 转发构造函数！

    SpecialPerson(SpecialPerson&& rhs)          // 移动构造函数；调用
    : Person(std::move(rhs))                    // 基类的
    { … }                                       // 转发构造函数！
};
```

正如注释所示，派生类的拷贝和移动构造函数并没有调用基类的拷贝和移动构造函数，它们调用的是基类的完美转发构造函数！要理解原因，请注意这些派生类函数是用 `SpecialPerson` 类型的实参传给基类的，然后再把模板实例化和重载决议带来的后果推演一遍。归根结底，这段代码无法编译，因为没有接受 `SpecialPerson` 的 `std::string` 构造函数。

我希望到这里我已经说服你：只要有可能，就应当避免对万能引用形参进行重载。但既然对万能引用进行重载是个坏主意，那么当你需要一个能转发大多数实参类型、却又需要以特殊方式处理某些实参类型的函数时，该怎么办呢？要把炒散的鸡蛋重新拼回去，办法不止一种。事实上，办法多到我专门用一整条来讨论它们。就是条款 27。下一条。继续读下去，你会直接撞上它。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 对万能引用进行重载，几乎总会导致万能引用重载被调用的频率超出预期。
    - 完美转发构造函数尤其成问题，因为对于非 `const` 左值，它们通常比拷贝构造函数匹配得更好，而且它们还能劫持派生类对基类拷贝和移动构造函数的调用。
