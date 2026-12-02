# 条款 27　熟悉对万能引用重载的替代方案 {#emc-27}

<div class="chap-en">卷二《Effective Modern C++》 · 第 5 章 右值引用、移动语义与完美转发 · Item 27</div>
<div class="chap-meta"><span>约 6328 字</span><span>阅读约 15 分钟</span><span>16 个代码块</span></div>

!!! abstract "本条要点"
    对万能引用重载之所以棘手，是因为万能引用对几乎任何实参都能给出精确匹配，从而抢走本应由其他重载、拷贝构造函数或移动构造函数处理的情形。本条依次考察几种替代方案：为函数取不同的名字、按 `const` 左值引用传递、按值传递、标签分派，以及用 `std::enable_if` 约束模板参与重载的资格。前三种方案为形参指定了具体类型，因此放弃了完美转发的高效；后两种方案保留完美转发，代价是某些实参无法被转发，而且出错时的报错信息既冗长又难懂。

条款 26 说明，对万能引用（universal reference）重载会引发各种各样的问题，独立函数如此，成员函数（尤其是构造函数）更是如此。不过那一款也给出了这种重载可能很有用的例子。要是它的行为能如我们所愿就好了！本条探讨达成所愿行为的种种途径：要么采用避免对万能引用重载的设计，要么以某种方式使用万能引用，从而约束它们所能匹配的实参类型。

接下来的讨论建立在条款 26 引入的示例之上。如果你最近没有读过那一款，最好在继续之前复习一遍。

## 放弃重载 {#s1}

条款 26 中的第一个例子 `logAndAdd`，代表了众多函数的情形：只要给本会成为重载的那几个函数取不同的名字，就能避开对万能引用重载的种种缺点。例如，两个 `logAndAdd` 重载可以拆成 `logAndAddName` 和 `logAndAddNameIdx`。可惜，这个做法对我们考虑过的第二个例子——`Person` 的构造函数——不管用，因为构造函数的名称是由语言固定的。再说，谁愿意放弃重载呢？

## 按 `const T&` 传递 {#s2}

另一种做法是退回 C++98，把按万能引用传递换成按 `const` 左值引用传递（pass-by-lvalue-reference-to-`const`）。事实上，这正是条款 26 考虑的第一种做法。它的缺点是这种设计不像我们希望的那样高效。既然现在已经知道了万能引用与重载之间的相互作用，那么为了保持简单而舍弃一些效率，也许是比当初看上去更有吸引力的取舍。

## 按值传递 {#s3}

有一种做法往往能在不增加任何复杂度的前提下把性能调高一档：把按引用传递的形参换成——这有点违反直觉——按值传递。这种设计遵循条款 41 的建议，即在确定会拷贝某个对象时就考虑按值传递它，所以关于其工作原理和效率的详细讨论，我留给那一款。这里我只展示这项技术如何用在 `Person` 例子中：

```cpp
class Person {
public:
    explicit Person(std::string n)    // 取代 T&& 构造函数；
    : name(std::move(n)) {}           // std::move 的用法见条款 41
    explicit Person(int idx)          // 和以前一样
    : name(nameFromIdx(idx)) {}
    …
private:
    std::string name;
};
```

因为不存在只接受一个整数的 `std::string` 构造函数，所以传给 `Person` 构造函数的所有 `int` 及类 `int` 实参（例如 `std::size_t`、`short`、`long`）都会被引向 `int` 那个重载。类似地，所有 `std::string` 类型的实参（以及可以据以创建 `std::string` 的东西，例如 `"Ruth"` 这样的字面量）都会被传给接受 `std::string` 的构造函数。因此调用方不会遇到任何意外。我猜你可能会说，有些人会感到意外：用 `0` 或 `NULL` 表示空指针时，竟会调用 `int` 那个重载。但这些人应该被送去读条款 8，并被要求反复读，直到一想到用 `0` 或 `NULL` 表示空指针就浑身不自在为止。

## 使用标签分派 {#s4}

无论按 `const` 左值引用传递还是按值传递，都不支持完美转发（perfect forwarding）。如果使用万能引用的动机就是完美转发，那我们就必须使用万能引用，别无选择。可是我们又不想放弃重载。那么，既不放弃重载、也不放弃万能引用，我们究竟怎样才能避免对万能引用重载呢？

其实并不难。重载函数的调用是这样决议的：考察所有重载的所有形参以及调用处的所有实参，然后选出整体匹配最好的那个函数——这里要考虑所有形参与实参的组合。万能引用形参通常对传入的任何东西都给出精确匹配，但如果万能引用所在形参列表中还有其他不是万能引用的形参，那么在这些非万能引用形参上足够糟糕的匹配，就能把带万能引用的重载踢出候选之列。这正是标签分派（tag dispatch）做法的基础，看一个例子会让上面的描述更容易理解。

我们将把标签分派用在 `logAndAdd` 例子上。下面是那个例子的代码，免得你为了查它而跑偏：

```cpp
std::multiset<std::string> names;    // 全局数据结构
template<typename T>                 // 记录日志并把 name
void logAndAdd(T&& name)             // 加入数据结构
{
    auto now = std::chrono::system_clock::now();
    log(now, "logAndAdd");
    names.emplace(std::forward<T>(name));
}
```

这个函数本身运转良好，但一旦我们引入那个接受 `int`、用于按索引查找对象的重载，我们就又回到了条款 26 的麻烦之地。本条的目标就是避免这种局面。我们不添加那个重载，而是重新实现 `logAndAdd`，让它把工作委派给另外两个函数：一个处理整型值，另一个处理其他一切。`logAndAdd` 本身将接受所有实参类型，整型的和非整型的都接受。

真正干活的两个函数都叫 `logAndAddImpl`，也就是说，我们会使用重载。其中一个函数接受万能引用。于是我们既有重载，又有万能引用。但每个函数还会接受第二个形参，用来指明传入的实参是否为整型。正是这第二个形参阻止我们跌进条款 26 描述的泥潭，因为我们会安排得让第二个形参成为决定选中哪个重载的因素。

是的，我知道，「废话废话废话，别说了，把代码拿出来！」没问题。下面是更新版 `logAndAdd` 一个几乎正确的实现：

```cpp
template<typename T>
void logAndAdd(T&& name)
{
    logAndAddImpl(std::forward<T>(name),
                  std::is_integral<T>());    // 不太正确
}
```

这个函数把它的形参转发给 `logAndAddImpl`，但它还传了一个实参，指明该形参的类型（`T`）是否为整型。至少，这是它应该做的。对于右值的整型实参，它确实做到了这一点。但是，正如条款 28 所解释的，如果把左值实参传给万能引用 `name`，为 `T` 推导出的类型将是左值引用。所以，如果把 `int` 类型的左值传给 `logAndAdd`，`T` 会被推导为 `int&`。那不是整型，因为引用不是整型。这意味着对任何左值实参，`std::is_integral<T>` 都为假，即使这个实参确实表示一个整型值。

看出问题就等于解决了问题，因为总是很顺手的标准 C++ 库提供了一个类型特征（type trait，见条款 9）`std::remove_reference`，它既做了名字所暗示的事，也做了我们所需的事：把一个类型上的引用修饰去掉。因此，正确书写 `logAndAdd` 的方式是：

```cpp
template<typename T>
void logAndAdd(T&& name)
{
    logAndAddImpl(
        std::forward<T>(name),
        std::is_integral<typename std::remove_reference<T>::type>()
    );
}
```

这样就行了。（在 C++14 中，你可以用 `std::remove_reference_t<T>` 代替上面那段显眼的长表达式，省下几次敲键盘。细节见条款 9。）

这件事处理完之后，我们就可以把注意力转向被调用的函数 `logAndAddImpl`。它有两个重载，第一个只适用于非整型（即 `std::is_integral<typename std::remove_reference<T>::type>::value` 为假的那种类型）：

```cpp
template<typename T>                                // 非整型
void logAndAddImpl(T&& name, std::false_type)       // 实参：把它
{                                                   // 加入全局
    auto now = std::chrono::system_clock::now();    // 数据结构
    log(now, "logAndAdd");
    names.emplace(std::forward<T>(name));
}
```

一旦理解了那个 `std::false_type` 形参背后的机制，这段代码就再直白不过了。从概念上说，`logAndAdd` 传给 `logAndAddImpl` 的是一个布尔值，指明传给 `logAndAdd` 的是不是整型；但 `true` 和 `false` 是运行期的值，而我们需要用重载决议——一种编译期现象——来选出正确的 `logAndAddImpl` 重载。这意味着我们需要一个对应于 `true` 的类型，以及另一个对应于 `false` 的类型。这种需求如此常见，以至于标准库以 `std::true_type` 和 `std::false_type` 之名提供了所需之物。`logAndAdd` 传给 `logAndAddImpl` 的实参，其类型继承自 `std::true_type`（若 `T` 为整型）或继承自 `std::false_type`（若 `T` 不是整型）。最终结果是：只有当 `T` 不是整型时，这个 `logAndAddImpl` 重载才是 `logAndAdd` 中那次调用的可行候选。

第二个重载覆盖相反的情形：当 `T` 是整型时。这时 `logAndAddImpl` 只需找出与传入索引对应的名字，再把那个名字传回 `logAndAdd`：

```cpp
std::string nameFromIdx(int idx);              // 和条款 26 中一样
void logAndAddImpl(int idx, std::true_type)    // 整型实参：查出
{                                              // 名字并调用
    logAndAdd(nameFromIdx(idx));               // logAndAdd
}
```

让接受索引的 `logAndAddImpl` 查出对应的名字并传给 `logAndAdd`（从那里它会被 `std::forward` 转发到另一个 `logAndAddImpl` 重载），我们就不必把记录日志的代码放进两个 `logAndAddImpl` 重载里了。

在这个设计中，`std::true_type` 和 `std::false_type` 这两个类型是「标签」，其唯一用途就是迫使重载决议朝着我们希望的方向走。注意，我们甚至没有给这些形参起名字。它们在运行期毫无用处，事实上我们希望编译器能认出这些标签形参未被使用，从而把它们从程序的执行映像中优化掉。（有些编译器确实会这么做，至少在某些时候如此。）`logAndAdd` 内部对重载实现函数的调用，通过促使恰当的标签对象被创建，把工作「分派」给了正确的重载。这个设计因此得名：标签分派。它是模板元编程的标准构件，你越是多看当代 C++ 库中的代码，就越常遇到它。

对我们的目的而言，标签分派重要的地方不在于它如何工作，而在于它如何让我们把万能引用和重载结合起来，而不落入条款 26 描述的问题。分派函数——`logAndAdd`——接受一个不受约束的万能引用形参，但这个函数并没有重载。实现函数——`logAndAddImpl`——是重载的，其中一个接受万能引用形参，但调用这些函数时的决议不仅取决于万能引用形参，还取决于标签形参；而标签的取值被设计成至多只有一个重载是可行匹配。于是，决定调用哪个重载的是标签。万能引用形参总会为其实参产生精确匹配这一事实，在这里无关紧要。

## 约束接受万能引用的模板 {#s5}

标签分派的一块基石，是存在单一的（未重载的）函数作为客户端 API。这个单一函数把待完成的工作分派给各个实现函数。创建未重载的分派函数通常很容易，但条款 26 考虑的第二种问题情形是个例外，即 `Person` 类的完美转发构造函数。编译器自己可能会生成拷贝构造函数和移动构造函数，所以即便你只写一个构造函数并在其中使用标签分派，某些构造函数调用仍可能由编译器生成的函数处理，从而绕过标签分派体系。说实话，真正的问题不在于编译器生成的函数有时会绕过标签分派设计，而在于它们并不总是绕过它。你几乎总是希望类的拷贝构造函数去处理拷贝该类型左值的请求，但正如条款 26 所演示的，提供接受万能引用的构造函数会导致在拷贝非 `const` 左值时调用万能引用构造函数（而不是拷贝构造函数）。那一款还解释了：当基类声明了完美转发构造函数时，若派生类以常规方式实现自己的拷贝和移动构造函数，通常被调用的会是基类的那个构造函数，尽管正确的行为应该是调用基类的拷贝和移动构造函数。

对于这类情形——接受万能引用的重载函数比你希望的更贪婪，却又不够贪婪，无法充当单一的分派函数——标签分派不是你要找的那个机器人。你需要另一种技术，一种能让你收紧条件、限制这个包含万能引用的函数模板在何种情况下允许被使用的技术。我的朋友，你需要的是 `std::enable_if`。

`std::enable_if` 给你一种办法，迫使编译器表现得仿佛某个特定的模板并不存在。这样的模板被称为处于禁用（disabled）状态。默认情况下所有模板都是启用的，但使用 `std::enable_if` 的模板只有当 `std::enable_if` 指定的条件被满足时才启用。在我们这里，我们希望仅当传入的类型不是 `Person` 时才启用 `Person` 的完美转发构造函数。如果传入的类型是 `Person`，我们就想禁用这个完美转发构造函数（即让编译器忽略它），因为这会促使类的拷贝或移动构造函数来处理该调用，而这正是用一个 `Person` 对象初始化另一个 `Person` 对象时我们想要的。

表达这个想法的办法并不特别困难，但语法很劝退，尤其是你以前从未见过的话，所以我带你慢慢来。`std::enable_if` 的条件部分外面还裹着一些样板，我们就从这部分说起。下面是 `Person` 中完美转发构造函数的声明，只展示了使用 `std::enable_if` 所必需的那部分。我只展示这个构造函数的声明，因为使用 `std::enable_if` 对函数的实现没有影响。实现与条款 26 中相同。

```cpp
class Person {
public:
    template<typename T,
             typename = typename std::enable_if<condition>::type>
    explicit Person(T&& n);
    …
};
```

要确切理解上面那部分到底在做什么，我很遗憾地建议你去查阅其他资料，因为其中的细节讲起来要费不少篇幅，而本书实在没有那么多空间。（查资料时，请一并研究「SFINAE」和 `std::enable_if`，因为正是 SFINAE 这项技术让 `std::enable_if` 得以工作。）这里我想专注于表达那个控制此构造函数是否启用的条件。

我们想指定的条件是：`T` 不是 `Person`，也就是说，这个模板化的构造函数只在 `T` 是 `Person` 之外的类型时才应被启用。多亏有一个判断两个类型是否相同的类型特征（`std::is_same`），看起来我们想要的条件是 `!std::is_same<Person, T>::value`。（注意表达式开头的「`!`」。我们要求 `Person` 与 `T` 不相同。）这已经很接近我们所需了，但并不完全正确，因为正如条款 28 所解释的，用左值初始化的万能引用，其推导类型永远是左值引用。这意味着对于下面这样的代码，

```cpp
Person p("Nancy");
auto cloneOfP(p);    // 用左值初始化
```

万能构造函数中的类型 `T` 将被推导为 `Person&`。类型 `Person` 与 `Person&` 并不相同，`std::is_same` 的结果会反映这一点：`std::is_same<Person, Person&>::value` 为 `false`。

如果我们更精确地思考一下「`Person` 中的模板化构造函数应仅在 `T` 不是 `Person` 时启用」这句话的意思，就会意识到：在考察 `T` 时，我们想忽略

- 它是不是引用。就判断万能引用构造函数是否应启用而言，类型 `Person`、`Person&` 和 `Person&&` 都与 `Person` 一样。

- 它是不是 `const` 或 `volatile`。在我们看来，`const Person`、`volatile Person` 和 `const volatile Person` 都与 `Person` 一样。

这意味着我们需要一种办法，在检查该类型是否与 `Person` 相同之前，先把 `T` 上的引用、`const` 和 `volatile` 统统剥掉。标准库又一次以类型特征的形式给了我们所需之物。这个特征就是 `std::decay`。`std::decay<T>::type` 与 `T` 相同，只是去掉了引用和 cv 限定符（即 `const` 或 `volatile` 限定符）。（我在这里略微含糊了事实，因为正如其名字所暗示的，`std::decay` 还会把数组和函数类型变成指针（见条款 1），但就本讨论而言，`std::decay` 的行为就是我所描述的那样。）于是，用来控制我们的构造函数是否启用的条件是

```cpp
!std::is_same<Person, typename std::decay<T>::type>::value
```

即：忽略任何引用和 cv 限定符之后，`Person` 与 `T` 不是同一类型。（正如条款 9 所解释的，`std::decay` 前面的 `typename` 是必需的，因为类型 `std::decay<T>::type` 依赖于模板形参 `T`。）

把这个条件塞进上面的 `std::enable_if` 样板，再把结果排一下版，以便看清各部分如何拼在一起，就得到 `Person` 完美转发构造函数的如下声明：

```cpp
class Person {
public:
    template<
        typename T,
        typename = typename std::enable_if<
            !std::is_same<Person,
                          typename std::decay<T>::type
            >::value
        >::type
    >
    explicit Person(T&& n);
    …
};
```

如果你以前从未见过这类东西，那真是你的福气。我之所以把这个设计留到最后讲，是有理由的。当你能用其他机制之一来避免混合使用万能引用和重载时（你几乎总是可以），你就应该那么做。不过，一旦你习惯了这种函数式的语法和泛滥的尖括号，它也没那么糟。更何况，它给了你一直追求的行为。有了上面的声明，用一个 `Person` 构造另一个 `Person`——无论左值还是右值，`const` 还是非 `const`，`volatile` 还是非 `volatile`——都绝不会调用接受万能引用的那个构造函数。

成功了，对吧？我们完工了！

呃，没有。先别庆祝。条款 26 还留着一根线头在那儿晃悠。我们得把它扎紧。

假设有一个派生自 `Person` 的类，以常规方式实现拷贝和移动操作：

```cpp
class SpecialPerson: public Person {
public:
    SpecialPerson(const SpecialPerson& rhs)    // 拷贝构造函数；调用
    : Person(rhs)                              // 基类的转发
    { … }                                      // 构造函数！
    SpecialPerson(SpecialPerson&& rhs)         // 移动构造函数；调用
    : Person(std::move(rhs))                   // 基类的转发
    { … }                                      // 构造函数！
    …
};
```

这就是我在条款 26 中展示过的同一段代码，连注释都一样，而那些注释，唉，依然准确。当我们拷贝或移动一个 `SpecialPerson` 对象时，我们期望用基类的拷贝和移动构造函数来拷贝或移动它的基类部分，但在这些函数里，我们把 `SpecialPerson` 对象传给了基类的构造函数；而由于 `SpecialPerson` 与 `Person` 不同（即便施加 `std::decay` 之后也不同），基类中的万能引用构造函数被启用，并且它乐呵呵地实例化出来，为 `SpecialPerson` 实参做了精确匹配。这种精确匹配胜过把 `SpecialPerson` 对象绑定到 `Person` 拷贝和移动构造函数中 `Person` 形参所需的派生类到基类的转换，所以在目前这份代码下，拷贝和移动 `SpecialPerson` 对象会用 `Person` 的完美转发构造函数来拷贝或移动它们的基类部分！又是条款 26 那出老戏。

派生类不过是遵循了实现派生类拷贝和移动构造函数的常规规则，所以这个问题的修复在基类，特别是在那个控制 `Person` 万能引用构造函数是否启用的条件里。我们现在意识到，我们并不想对 `Person` 之外的任何实参类型启用这个模板化构造函数，而是想对 `Person` 或派生自 `Person` 的类型之外的任何实参类型启用它。讨厌的继承！

听到标准类型特征中有一个能判断某个类型是否派生自另一个类型，你不该感到意外。它叫 `std::is_base_of`。如果 `T2` 派生自 `T1`，那么 `std::is_base_of<T1, T2>::value` 为 `true`。类型被认为派生自自身，所以 `std::is_base_of<T, T>::value` 为 `true`。这很方便，因为我们想把控制 `Person` 完美转发构造函数的条件改成：仅当类型 `T` 剥去引用和 cv 限定符之后既不是 `Person`、也不是派生自 `Person` 的类时，才启用该构造函数。用 `std::is_base_of` 代替 `std::is_same` 就得到了所需之物：

```cpp
class Person {
public:
    template<
        typename T,
        typename = typename std::enable_if<
            !std::is_base_of<Person,
                            typename std::decay<T>::type
            >::value
        >::type
    >
    explicit Person(T&& n);
    …
};
```

现在我们终于完工了。前提是我们在用 C++11 写代码。如果用的是 C++14，这段代码照样能用，但我们还可以为 `std::enable_if` 和 `std::decay` 使用别名模板，把那些 `typename` 和 `::type` 的累赘去掉，于是得到这段稍显可口的代码：

```cpp
class Person {                                 // C++14
public:
    template<
        typename T,
        typename = std::enable_if_t<           // 这里代码更少
            !std::is_base_of<Person,
                            std::decay_t<T>    // 这里也是
            >::value
        >                                      // 还有这里
    >
    explicit Person(T&& n);
    …
};
```

好吧，我承认：我撒谎了。我们还没完工。但就快了。就差一点点。真的。

我们已经看到如何用 `std::enable_if` 有选择地禁用 `Person` 的万能引用构造函数，好让某些实参类型由类的拷贝和移动构造函数来处理；但我们还没看到如何用它区分整型和非整型实参。毕竟那才是我们最初的目标；构造函数歧义问题只是我们半路上被卷进来的事。我们需要做的——我确实认为要做的就这些——是：(1) 添加一个 `Person` 构造函数重载来处理整型实参；(2) 进一步约束模板化构造函数，使它对这类实参处于禁用状态。把这些材料连同我们讨论过的一切倒进锅里，文火慢炖，然后品味成功的香气：

```cpp
class Person {
public:
    template<
        typename T,
        typename = std::enable_if_t<
            !std::is_base_of<Person, std::decay_t<T>>::value
            &&
            !std::is_integral<std::remove_reference_t<T>>::value
        >
    >
    explicit Person(T&& n)        // std::string 及可转换为
    : name(std::forward<T>(n))    // std::string 的实参的
    { … }                         // 构造函数
    explicit Person(int idx)      // 整型实参的构造函数
    : name(nameFromIdx(idx))
    { … }
    …                             // 拷贝和移动构造函数等
private:
    std::string name;
};
```

瞧！一件美物！好吧，对有点模板元编程癖好的人来说，这份美也许才最明显，但事实仍然是：这种做法不仅把事情办成了，而且办得格外漂亮。因为它使用完美转发，所以提供了最高的效率；又因为它驾驭了万能引用与重载的组合，而不是禁止这个组合，所以这项技术可以用在重载无法避免的场合（例如构造函数）。

## 取舍 {#s6}

本条考察的前三种技术——放弃重载、按 `const T&` 传递、按值传递——为被调函数中的每个形参指定了类型。后两种技术——标签分派和约束模板的启用资格——使用完美转发，因而不为形参指定类型。这个根本性的决定——指不指定类型——是有后果的。一般来说，完美转发更高效，因为它避免了仅仅为了符合形参声明的类型而创建临时对象。就 `Person` 构造函数而言，完美转发允许把 `"Nancy"` 这样的字符串字面量直接转发给 `Person` 内部 `std::string` 的构造函数；而不使用完美转发的技术则必须由该字符串字面量创建一个临时 `std::string` 对象，才能满足 `Person` 构造函数的形参规格。

但完美转发也有缺点。其一是有些种类的实参无法被完美转发，尽管它们可以传给接受特定类型的函数。条款 30 探讨这些完美转发失败的情形。

第二个问题是客户端传入无效实参时错误信息的可理解性。例如，假设某个创建 `Person` 对象的客户端传入一个由 `char16_t`（C++11 为表示 16 位字符而引入的类型）而非 `char`（`std::string` 由 `char` 组成）构成的字符串字面量：

```cpp
Person p(u"Konrad Zuse");    // "Konrad Zuse" 由 const char16_t
                             // 类型的字符组成
```

若用本条考察的前三种做法，编译器会看到可用的构造函数接受 `int` 或 `std::string`，并给出大致直截了当的错误信息，说明无法从 `const char16_t[12]` 转换到 `int` 或 `std::string`。

然而，若采用基于完美转发的做法，这个 `const char16_t` 数组会毫无怨言地绑定到构造函数的形参上。从那里它被转发给 `Person` 的 `std::string` 数据成员的构造函数，只有到了那一步，才会发现调用方传入的东西（一个 `const char16_t` 数组）与所要求的东西（`std::string` 构造函数可接受的任何类型）不匹配。由此产生的错误信息很可能，呃，相当壮观。在我使用的某个编译器上，它有 160 多行。

在这个例子里，万能引用只被转发了一次（从 `Person` 构造函数到 `std::string` 构造函数），但系统越复杂，万能引用就越可能在最终抵达那个判定实参类型是否可接受的场所之前，被转发穿过好几层函数调用。万能引用被转发的次数越多，出错时的错误信息就可能越让人费解。许多开发者认为，单是这个问题就足以让他们把万能引用形参保留给那些把性能放在首位的接口。

就 `Person` 而言，我们知道转发函数的万能引用形参应当是 `std::string` 的初始化物，所以可以用 `static_assert` 来验证它能否扮演这个角色。`std::is_constructible` 这个类型特征执行编译期测试，判定某个类型的对象能否由另一个（或另一组）类型的对象构造出来，所以这个断言很容易写：

```cpp
class Person {
public:
    template<    // 和以前一样
        typename T,
        typename = std::enable_if_t<
            !std::is_base_of<Person, std::decay_t<T>>::value
            &&
            !std::is_integral<std::remove_reference_t<T>>::value
        >
    >
    explicit Person(T&& n)
    : name(std::forward<T>(n))
    {
        // 断言可以由一个 T 对象创建 std::string
        static_assert(
            std::is_constructible<std::string, T>::value,
            "Parameter n can't be used to construct a std::string"
        );
        …        // 通常的构造函数工作在这里
    }
    …            // Person 类的其余部分（和以前一样）
};
```

这样一来，如果客户端代码试图用一个无法用来构造 `std::string` 的类型创建 `Person`，就会产生所指定的错误信息。不幸的是，在这个例子里 `static_assert` 位于构造函数体内，而作为成员初始化列表一部分的转发代码排在它前面。在我使用的编译器上，结果是：由 `static_assert` 产生的那些友好、可读的信息，要等到常规的错误信息（多达 160 多行）全部输出之后才出现。

## 要点回顾 {#s7}

!!! tip "要点回顾"
    - 对万能引用与重载的组合，替代方案包括使用不同的函数名、按 `const` 左值引用传递形参、按值传递形参，以及使用标签分派。
    - 通过 `std::enable_if` 约束模板，可以让万能引用与重载并存，但它控制的是编译器可以在什么条件下使用万能引用重载。
    - 万能引用形参往往有性能上的优势，但通常也有易用性上的劣势。
