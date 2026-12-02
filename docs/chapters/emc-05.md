# 条款 5　优先选用 auto，而非显式类型声明 {#emc-05}

<div class="chap-en">卷二《Effective Modern C++》 · 第 2 章 auto · Item 5</div>
<div class="chap-meta"><span>约 2820 字</span><span>阅读约 7 分钟</span><span>13 个代码块</span></div>

!!! abstract "本条要点"
    `auto` 声明的变量必须初始化，类型由初始化器推导而来，因此天然免疫那些因手工写错类型而引入的隐式转换，还能直接持有只有编译器知道的类型（比如闭包），并在重构时自动跟随类型变化。用 `std::function` 保存闭包比用 `auto` 更大、更慢，还可能抛出内存不足异常；而 `unsigned`、`std::pair<std::string, int>` 这类“类型捷径”会把元素悄悄拷贝进临时对象。`auto` 只是选项而非强制，但显式写出类型往往只是在给自己制造出错的机会。

啊，这份简单的快乐：

```cpp
int x;
```

等等。该死。我忘了初始化 `x`，所以它的值是不确定的。也许吧。它其实可能被初始化成了零。这取决于上下文。唉。

算了。我们接着欣赏另一种简单的快乐：声明一个局部变量，并用解引用迭代器（iterator）的结果来初始化它：

```cpp
template<typename It>          // 实现 dwim（“do what I mean”，
void dwim(It b, It e)          // 按我的本意行事）的算法，
{                              // 作用于从 b 到 e 范围内的
  while (b != e) {             // 所有元素
    typename std::iterator_traits<It>::value_type
      currValue = *b;
    …
  }
}
```

呃。用 `typename std::iterator_traits<It>::value_type` 来表达迭代器所指向的值的类型？真的吗？我一定是在记忆里把这段究竟有多“有趣”给屏蔽掉了。该死。等等——这话我是不是已经说过了？

好吧，简单的快乐（第三回）：声明一个类型为闭包（closure）的局部变量所带来的愉悦。哦，对了。闭包的类型只有编译器知道，因此根本写不出来。唉。该死。

该死，该死，该死！用 C++ 编程，根本不是它本该有的那种愉悦体验！

嗯，过去确实不是。但从 C++11 起，拜 `auto` 所赐，所有这些问题都烟消云散了。`auto` 变量的类型由初始化器（initializer）推导得出，因此它们必须被初始化。这意味着，当你在现代 C++ 的高速公路上飞驰而过时，可以顺带向一大堆未初始化变量问题挥手告别：

```cpp
int x1;                        // 可能未初始化
auto x2;                       // 错误！必须提供初始化器
auto x3 = 0;                   // 没问题，x 的值是良定义的
```

这条高速公路上也没有另一类坑洼，即声明一个取值为解引用迭代器结果的局部变量所带来的麻烦：

```cpp
template<typename It>          // 同前
void dwim(It b, It e)
{
  while (b != e) {
    auto currValue = *b;
    …
  }
}
```

而且，由于 `auto` 使用了类型推导（type deduction，见条款 2），它能表示只有编译器才知道的类型：

```cpp
auto derefUPLess =                             // 比较函数，用于比较
  [](const std::unique_ptr<Widget>& p1,        // 分别由 std::unique_ptr
     const std::unique_ptr<Widget>& p2)        // 指向的 Widget
  { return *p1 < *p2; };
```

非常酷。到了 C++14，温度还会进一步下降，因为 lambda 表达式的形参也可以涉及 `auto`：

```cpp
auto derefLess =                               // C++14 的比较函数，
  [](const auto& p1,                           // 用于比较任意类指针
     const auto& p2)                           // 对象所指向的值
  { return *p1 < *p2; };
```

酷归酷，也许你在想：我们其实并不真的需要 `auto` 来声明保存闭包的变量，因为可以用 `std::function` 对象。没错，确实可以，不过这大概不是你在想的。而且说不定你现在想的是：“`std::function` 对象是什么？”那我们来把这一点讲清楚。

`std::function` 是 C++11 标准库中的一个模板，它把函数指针（function pointer）的概念一般化了。然而，函数指针只能指向函数，`std::function` 对象却可以指涉任何可调用对象（callable object），也就是任何能像函数那样被调用的东西。正如创建函数指针时必须指定所要指向的函数类型（即你想指向的函数的签名），创建 `std::function` 对象时也必须指定它所指涉的函数的类型。这要通过 `std::function` 的模板形参来完成。例如，要声明一个名为 `func` 的 `std::function` 对象，让它能指涉任何仿佛具有如下签名的可调用对象，

```cpp
bool(const std::unique_ptr<Widget>&,   // std::unique_ptr<Widget>
     const std::unique_ptr<Widget>&)   // 比较函数的 C++11 签名
```

就应该这样写：

```cpp
std::function<bool(const std::unique_ptr<Widget>&,
                   const std::unique_ptr<Widget>&)> func;
```

由于 lambda 表达式会产生可调用对象，所以闭包可以存进 `std::function` 对象。这意味着我们可以不用 `auto`，而这样声明 C++11 版本的 `derefUPLess`：

```cpp
std::function<bool(const std::unique_ptr<Widget>&,
                   const std::unique_ptr<Widget>&)>
  derefUPLess = [](const std::unique_ptr<Widget>& p1,
                   const std::unique_ptr<Widget>& p2)
                 { return *p1 < *p2; };
```

重要的是要认识到，就算撇开句法上的啰嗦和重复形参类型的必要性，使用 `std::function` 与使用 `auto` 也并非一回事。一个保存闭包的 `auto` 声明变量，其类型与闭包相同，因此它占用的内存也恰好是闭包所需的那一份。而保存闭包的 `std::function` 声明变量，其类型是 `std::function` 模板的一个实例化，对任意给定签名，这个实例化的尺寸是固定的。这个尺寸未必足以容纳被要求存储的闭包，一旦不够，`std::function` 的构造函数就会分配堆内存来存放该闭包。结果就是，`std::function` 对象通常比 `auto` 声明的对象占用更多内存。而且，由于实现细节限制了内联、产生了间接函数调用，通过 `std::function` 对象调用闭包几乎肯定比通过 `auto` 声明的对象调用更慢。换句话说，`std::function` 方案一般比 `auto` 方案更大也更慢，而且还可能抛出内存不足的异常。此外，正如你在上面的例子中所见，写一个“`auto`”可比写出 `std::function` 实例化的类型轻松得多。在“保存闭包”这场 `auto` 与 `std::function` 的较量中，`auto` 基本已经胜券在握。（对保存 `std::bind` 调用结果这件事，也能给出类似的论证说明 `auto` 优于 `std::function`，不过无论如何，在条款 34 中我会尽力说服你改用 lambda，而不是 `std::bind`。）

`auto` 的优势不止于避免未初始化变量、避免冗长的变量声明，以及直接持有闭包的能力。还有一项优势，是能避开我所说的“类型捷径”（type shortcuts）带来的问题。下面这段代码你大概见过——甚至可能写过：

```cpp
std::vector<int> v;
…
unsigned sz = v.size();
```

`v.size()` 的官方返回类型是 `std::vector<int>::size_type`，但鲜有开发者知道这一点。`std::vector<int>::size_type` 依规定是一种无符号整数类型，于是很多程序员认为 `unsigned` 就够用了，写下了上面这样的代码。这会带来一些颇有意思的后果。例如在 32 位 Windows 上，`unsigned` 和 `std::vector<int>::size_type` 尺寸相同；但在 64 位 Windows 上，`unsigned` 是 32 位，而 `std::vector<int>::size_type` 是 64 位。这意味着在 32 位 Windows 下能正常工作的代码，在 64 位 Windows 下可能行为不正确，而当你把应用从 32 位移植到 64 位时，谁愿意把时间花在这类问题上？

使用 `auto` 就能确保你不必操这份心：

```cpp
auto sz = v.size();   // sz 的类型是 std::vector<int>::size_type
```

对使用 `auto` 是否明智仍然心存疑虑？那就看看下面这段代码：

```cpp
std::unordered_map<std::string, int> m;
…
for (const std::pair<std::string, int>& p : m)
{
  … // 对 p 做些什么
}
```

这看上去完全合理，但存在一个问题。你看出来了吗？

要察觉哪里不对，需要记得 `std::unordered_map` 的键部分是 `const` 的，所以哈希表（`std::unordered_map` 本质就是这么个东西）中 `std::pair` 的类型并不是 `std::pair<std::string, int>`，而是 `std::pair<const std::string, int>`。可上面那个循环里为变量 `p` 声明的类型并不是它。于是，编译器会努力寻找一种办法，把 `std::pair<const std::string, int>` 对象（即哈希表中的东西）转换成 `std::pair<std::string, int>` 对象（`p` 的声明类型）。它们会成功：办法是为 `m` 中的每个对象分别拷贝出一份 `p` 想要绑定的那种类型的临时对象，然后让引用 `p` 绑定到那个临时对象上。每轮循环结束时，这个临时对象都会被销毁。如果你写了这个循环，多半会被这种行为吓一跳，因为你几乎肯定是只想让引用 `p` 绑定到 `m` 中的每一个元素上。

这类无意的类型不匹配可以用 `auto` 消解掉：

```cpp
for (const auto& p : m)
{
  … // 同前
}
```

这不仅更高效，也更好写。此外，这段代码还有一个非常讨人喜欢的特性：如果你取 `p` 的地址，你得到的必定是指向 `m` 中某个元素的指针。而在不用 `auto` 的代码里，你取到的是指向临时对象的指针——一个在循环迭代结束时就会被销毁的对象。

最后两个例子——本该写 `std::vector<int>::size_type` 的地方写了 `unsigned`，本该写 `std::pair<const std::string, int>` 的地方写了 `std::pair<std::string, int>`——说明了显式指定类型如何导致你既不想要也不曾预料到的隐式转换。如果你把 `auto` 用作目标变量的类型，就不必担心所声明变量的类型与用于初始化它的表达式的类型之间出现不匹配。

因此，优先选用 `auto` 而非显式类型声明有若干理由。不过 `auto` 也并非完美。每个 `auto` 变量的类型都由其初始化表达式推导得出，而某些初始化表达式的类型既非你所预期，也非你所愿。这类情形在什么条件下出现、以及你可以如何应对，已在条款 2 和条款 6 中讨论过，这里我不再赘述。接下来，我要转而谈谈你在用 `auto` 取代传统类型声明时可能有的另一种顾虑：最终源码的可读性。

先深呼吸，放松一下。`auto` 是一种选项，不是一道命令。如果你凭专业判断认为，使用显式类型声明会让代码更清晰、更易维护，或在其他方面更好，你完全可以继续这样写。但请记住，C++ 采纳编程语言界通常所称的类型推断（type inference），并非开创新河。其他静态类型的命令式语言（例如 C#、D、Scala、Visual Basic）都有或多或少对等的特性，更不用说各种静态类型的函数式语言（例如 ML、Haskell、OCaml、F# 等）。部分原因在于动态类型语言如 Perl、Python 和 Ruby 的成功——在这些语言里，变量很少被显式标注类型。软件开发社区在类型推断方面积累了丰富的经验，并且已经表明，这种技术与大型工业级代码库的创建和维护之间毫无矛盾。

有些开发者感到不安，因为使用 `auto` 之后，就没法靠扫一眼源码来确定对象的类型。然而，IDE 显示对象类型的能力常常能缓解这个问题（即便把条款 4 中提到的 IDE 类型显示问题考虑在内），而且在许多情况下，对对象类型作稍微抽象的把握，与知道精确类型一样有用。例如，常常只要知道某个对象是容器、是计数器还是智能指针就足够了，而不必知道它究竟是哪种容器、哪种计数器或哪种智能指针。只要变量名起得好，这类抽象的类型信息几乎总是近在手边。

事实是，显式写出类型，往往不过是给细微错误——无论出在正确性上、效率上，还是两者兼有——多开了一道门。此外，`auto` 类型的变量会随其初始化表达式的类型变化而自动变化，这意味着有些重构会因为使用 `auto` 而变得容易。例如，若某个函数声明返回 `int`，而你后来觉得用 `long` 更好，那么只要调用该函数的结果存放在 `auto` 变量里，下次编译时调用方代码就会自动更新。如果结果存放在显式声明为 `int` 的变量里，你就得找出所有调用点，逐个修改。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `auto` 变量必须初始化，一般免疫那些可能导致可移植性或效率问题的类型不匹配，能减轻重构的负担，而且与显式指定类型的变量相比通常打字更少。
    - `auto` 类型的变量也会落入条款 2 和条款 6 所述的陷阱。
