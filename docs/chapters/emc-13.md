# 条款 13　优先选用 const_iterator，而非 iterator {#emc-13}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 13</div>
<div class="chap-meta"><span>约 1814 字</span><span>阅读约 4 分钟</span><span>5 个代码块</span></div>

!!! abstract "本条要点"
    `const_iterator` 是 STL 中与「指向 `const` 的指针」的对等物，而「只要可能就用 `const`」这条标准做法自然要求：需要迭代器却不需要修改所指内容时，就该用 `const_iterator`。可在 C++98 里，`const_iterator` 的支持相当寒碜——难以创建、难以使用，插入和删除还只认 `iterator`。C++11 让这件事变得实用：`cbegin`/`cend` 随取随用，`insert`、`erase` 也接受 `const_iterator`；剩下的缺口只在最大化通用的库代码里，那里应当优先使用非成员的 `begin`、`end` 等版本，而 C++14 又补齐了 C++11 漏掉的非成员 `cbegin`、`cend` 等。

`const_iterator` 是 STL 中与「指向 `const` 的指针」（pointers-to-`const`）对等的东西。它们指向的值不允许被修改。「只要可能就用 `const`」这一标准做法要求：每当你需要一个迭代器（iterator），却不需要修改该迭代器所指的内容时，就应该使用 `const_iterator`。

这在 C++98 与在 C++11 中同样成立，但在 C++98 里，`const_iterator` 得到的支持只是半心半意的。创建它们并不那么容易，而一旦你有了一个，能使用它的方式也很有限。例如，假设你想在一个 `std::vector<int>` 中查找 1983 首次出现的位置（1983 年，是「C++」取代「C with Classes」成为这门编程语言名字的年份），然后在该位置插入值 1998（第一版 ISO C++ 标准被采纳的年份）。如果该 vector 中没有 1983，插入就应该发生在该 vector 的末尾。在 C++98 中用 `iterator`，这很容易：

```cpp
std::vector<int> values;
…
std::vector<int>::iterator it =
std::find(values.begin(),values.end(), 1983);
values.insert(it, 1998);
```

但在这里 `iterator` 并不是真正合适的选择，因为这段代码从不修改 `iterator` 所指的内容。把代码改用 `const_iterator` 本该是件微不足道的事，但在 C++98 里，这绝不是。下面是一种在概念上说得通、但仍然不正确的做法：

```cpp
typedef std::vector<int>::iterator IterT;             // 类型
typedef std::vector<int>::const_iterator ConstIterT;  // 定义
std::vector<int> values;
…
ConstIterT ci =
std::find(static_cast<ConstIterT>(values.begin()),    // 强制转换
static_cast<ConstIterT>(values.end()),                // 强制转换
1983);
values.insert(static_cast<IterT>(ci), 1998);          // 可能无法
                                                      // 编译；见下文
```

当然，这些 `typedef` 并非必需，但它们让代码里的强制转换更好写。（如果你想知道我为什么展示 `typedef`，而不是遵循条款 9 的建议改用别名声明（alias declaration），那是因为这个例子展示的是 C++98 代码，而别名声明是 C++11 才引入的特性。）

调用 `std::find` 时的这些强制转换之所以存在，是因为 `values` 是个非 `const` 容器，而在 C++98 中，没有简单的方法能从非 `const` 容器取得 `const_iterator`。严格说来这些强制转换并不必要，因为还可以用其他方式得到 `const_iterator`（例如，你可以把 `values` 绑定到一个指向 `const` 的引用变量上，然后在代码中用那个变量代替 `values`），但无论如何，为非 `const` 容器的元素取得 `const_iterator`，这个过程总得费一番扭曲的功夫。

一旦你拿到了 `const_iterator`，情况往往还会更糟，因为在 C++98 中，插入（以及删除）的位置只能用 `iterator` 来指定，`const_iterator` 是不被接受的。这就是为什么在上面的代码里，我把那个（我小心翼翼从 `std::find` 得来的）`const_iterator` 强制转换成了 `iterator`：把 `const_iterator` 传给 `insert` 无法通过编译。

说实话，我展示的代码也可能编译不过，因为从 `const_iterator` 到 `iterator` 并没有可移植的转换方式，即使用 `static_cast` 也不行。就连被称为语义大锤的 `reinterpret_cast` 也干不了这活儿。（这并非 C++98 的局限，在 C++11 中同样如此。`const_iterator` 就是不能转换成 `iterator`，无论它看起来多么应该能转。）确实有一些可移植的办法能生成指向 `const_iterator` 所指位置的 `iterator`，但它们并不显然、并不普遍适用，也不值得在本书中讨论。再说，我希望到这里我的意思已经清楚了：`const_iterator` 在 C++98 里实在太麻烦，通常不值得费这个劲。归根结底，开发者并不是「只要可能」就用 `const`，而是「只要实际可行」就用 `const`，而在 C++98 里，`const_iterator` 恰恰不太实际可行。

这一切在 C++11 中全都变了。如今 `const_iterator` 既容易获得，也容易使用。容器成员函数 `cbegin` 和 `cend` 会产生 `const_iterator`，即便对非 `const` 容器也是如此；而用迭代器来标识位置的 STL 成员函数（如 `insert` 和 `erase`）实际上接受 `const_iterator`。把最初那段使用 `iterator` 的 C++98 代码改成使用 `const_iterator` 的 C++11 代码，真正是微不足道的：

```cpp
std::vector<int> values;                          // 与之前相同
…
auto it =                                         // 使用 cbegin
std::find(values.cbegin(),values.cend(), 1983);   // 和 cend
values.insert(it, 1998);
```

这才是使用 `const_iterator` 的实用代码！

C++11 对 `const_iterator` 的支持稍显不足的场合，几乎只剩一个：当你想编写最大化通用的库代码（maximally generic library code）时。这类代码要考虑的是，有些容器和类容器（container-like）数据结构把 `begin` 和 `end`（外加 `cbegin`、`cend`、`rbegin` 等）作为非成员函数（non-member function）提供，而不是作为成员提供。内置数组就是这种情况，一些接口仅由自由函数（free function）构成的第三方库也是这种情况。因此，最大化通用的代码会使用非成员函数，而不是假定成员版本存在。

例如，我们可以把一直在摆弄的代码泛化成下面这样一个 `findAndInsert` 模板：

```cpp
template<typename C, typename V>
void findAndInsert(C& container,            // 在 container 中查找
const V& targetVal,                         // targetVal 首次
const V& insertVal)                         // 出现的位置，
{                                           // 然后把 insertVal
using std::cbegin;                          // 插入到那里
using std::cend;
auto it = std::find(cbegin(container),      // 非成员 cbegin
cend(container),                            // 非成员 cend
targetVal);
container.insert(it, insertVal);
}
```

这在 C++14 中工作良好，但遗憾的是，在 C++11 中不行。由于标准化过程中的一个疏忽，C++11 增加了非成员函数 `begin` 和 `end`，却没能增加 `cbegin`、`cend`、`rbegin`、`rend`、`crbegin` 和 `crend`。C++14 纠正了这个疏忽。

如果你用的是 C++11，你想写最大化通用的代码，而你使用的库中没有任何一个提供缺失的非成员 `cbegin` 及其伙伴的模板，那你可以轻松地自己拼出实现来。例如，下面是非成员 `cbegin` 的一种实现：

```cpp
template <class C>
auto cbegin(const C& container)->decltype(std::begin(container))
{
return std::begin(container); // 见下面的解释
}
```

看到非成员 `cbegin` 并不调用成员 `cbegin`，你很惊讶，对吧？我当时也是。但顺着逻辑走一遍。这个 `cbegin` 模板接受任何代表类容器数据结构的类型 `C` 的实参，并通过它那个指向 `const` 的引用形参 `container` 来访问这个实参。如果 `C` 是常规容器类型（例如 `std::vector<int>`），那么 `container` 就会是该容器 `const` 版本的引用（例如 `const std::vector<int>&`）。对 `const` 容器调用（C++11 提供的）非成员 `begin` 函数，得到的是一个 `const_iterator`，而这个迭代器正是该模板返回的东西。这样实现的好处在于：即使容器提供了 `begin` 成员函数（对容器而言，C++11 的非成员 `begin` 正是调用它），却没有提供 `cbegin` 成员，这种做法依然有效。因此，你可以把这个非成员 `cbegin` 用在只直接支持 `begin` 的容器上。

如果 `C` 是内置数组类型，这个模板同样有效。此时 `container` 成为指向 `const` 数组的引用。C++11 为数组提供了非成员 `begin` 的一个特化版本，返回指向数组首元素的指针。`const` 数组的元素是 `const` 的，所以非成员 `begin` 为 `const` 数组返回的指针是指向 `const` 的指针，而指向 `const` 的指针事实上就是数组的 `const_iterator`。（关于模板如何针对内置数组特化，见条款 1 中关于「接受数组引用形参的模板」的类型推导的讨论。）

还是回到根本。本条的重点是鼓励你尽可能使用 `const_iterator`。其根本动机——只要有意义就使用 `const`——早于 C++11 就已经存在，但在 C++98 里，与迭代器打交道时它根本不可行。在 C++11 中，它非常可行，而 C++14 又收拾了 C++11 遗留下的少数未尽事宜。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 优先选用 `const_iterator`，而非 `iterator`。
    - 在最大化通用的代码中，优先选用非成员版本的 `begin`、`end`、`rbegin` 等，而非它们的成员函数对应物。
