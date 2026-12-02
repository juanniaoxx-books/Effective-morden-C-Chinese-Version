# 条款 10　优先选用限定作用域的枚举，而非未限定作用域的枚举 {#emc-10}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 10</div>
<div class="chap-meta"><span>约 2521 字</span><span>阅读约 6 分钟</span><span>23 个代码块</span></div>

!!! abstract "本条要点"
    C++98 的 `enum` 把枚举量的名字泄漏到枚举所在的作用域，还允许枚举量隐式转换成整型，于是命名空间污染和毫无意义的比较、调用都成了合法代码。C++11 的 `enum class` 把枚举量限定在枚举自身的作用域内，不再隐式转换，需要时用 `static_cast` 显式转换。限定作用域的枚举还能指定底层类型，并且总是可以前置声明，从而减少编译依赖；唯一仍值得使用未限定作用域枚举的场合，是拿它给 `std::tuple` 的字段编号。

作为一般规则，在花括号内声明一个名字，就把这个名字的可见性限制在花括号所定义的作用域内。C++98 风格的 `enum` 中声明的枚举量（enumerator）却不是这样。这些枚举量的名字属于包含该 `enum` 的作用域，这意味着该作用域内任何别的东西都不能再使用相同的名字：

```cpp
enum Color { black, white, red };   // black、white、red 与
                                    // Color 处在同一作用域
auto white = false;                 // 错误！white 已在此
                                    // 作用域中声明
```

这些枚举量的名字会泄漏进包含其 `enum` 定义的作用域，这一事实造就了这类 `enum` 的正式术语：未限定作用域的枚举（unscoped enum）。它们在 C++11 中的新对应物——限定作用域的枚举（scoped enum）——则不会以这种方式泄漏名字：

```cpp
enum class Color { black, white, red };  // black、white、red
                                         // 都限定在 Color 内
auto white = false;                      // 没问题，作用域内
                                         // 没有别的 "white"
Color c = white;                         // 错误！此作用域中没有
                                         // 名为 "white" 的枚举量
Color c = Color::white;                  // 没问题
auto c = Color::white;                   // 也没问题（且符合
                                         // 条款 5 的建议）
```

因为限定作用域的 `enum` 是通过「`enum` `class`」声明的，它们有时被称为 `enum` class。

限定作用域的 `enum` 所带来的命名空间污染（namespace pollution）的减少，本身就足以成为优先选用它们而非其未限定作用域的同类，但限定作用域的 `enum` 还有第二个有力的优势：它们的枚举量具有强得多的类型。未限定作用域的 `enum` 的枚举量会隐式转换到整型（并由此再转换到浮点类型）。因此，像下面这样语义上的荒唐行径是完全合法的：

```cpp
enum Color { black, white, red };          // 未限定作用域的 enum
std::vector<std::size_t>                   // 返回 x 的质因数
primeFactors(std::size_t x);               // 的函数
Color c = red;
…
if (c < 14.5) {                            // 拿 Color 和 double 比较（！）
  auto factors =                           // 计算一个 Color 的
    primeFactors(c);                       // 质因数（！）
  …
}
```

然而，只要在「`enum`」后面加一个简单的「`class`」，从而把一个未限定作用域的 `enum` 变成限定作用域的，情况就大不相同了。从限定作用域的 `enum` 的枚举量到任何其他类型都不存在隐式转换：

```cpp
enum class Color { black, white, red };  // enum 现在有了作用域
Color c = Color::red;                    // 和之前一样，只是
…                                        // 多了作用域限定符
if (c < 14.5) {                          // 错误！无法比较
                                         // Color 和 double
  auto factors =                         // 错误！不能把 Color 传给
    primeFactors(c);                     // 期望 std::size_t 的函数
  …
}
```

如果你确实想执行从 `Color` 到其他类型的转换，那就照你一贯扭曲类型系统的做法去做——用强制转换（cast）：

```cpp
if (static_cast<double>(c) < 14.5) {           // 古怪的代码，但
                                               // 它是合法的
  auto factors =                               // 可疑，但
    primeFactors(static_cast<std::size_t>(c)); // 它编译得过
  …
}
```

看起来限定作用域的 `enum` 相对于未限定作用域的 `enum` 还有第三个优势，因为限定作用域的 `enum` 可以前置声明（forward declaration），也就是说，它们的名字可以在不指定枚举量的情况下声明：

```cpp
enum Color;         // 错误！
enum class Color;   // 没问题
```

这是一种误导。在 C++11 中，未限定作用域的 `enum` 同样可以前置声明，只是要先多做一点工作。这点工作源自这样一个事实：C++ 中每个 `enum` 都有一个由编译器决定的整型底层类型（underlying type）。对于像 `Color` 这样的未限定作用域的 `enum`，

```cpp
enum Color { black, white, red };
```

编译器可能选择 `char` 作为底层类型，因为只有三个值要表示。然而，有些 `enum` 的值域要大得多，例如：

```cpp
enum Status { good = 0,
              failed = 1,
              incomplete = 100,
              corrupt = 200,
              indeterminate = 0xFFFFFFFF
            };
```

这里要表示的值从 `0` 一直排到 `0xFFFFFFFF`。除非在不寻常的机器上（那里的 `char` 至少由 32 位组成），编译器不得不为 `Status` 值的表示挑一个比 `char` 更大的整型。为了高效利用内存，编译器常常想为一个 `enum` 挑选足以表示其枚举量取值范围的最小底层类型。在某些情况下，编译器会为速度而不是尺寸做优化，这时它们可能不会选择最小允许的底层类型，但它们肯定希望能为尺寸做优化。为使这一点成为可能，C++98 只支持 `enum` 定义（即列出全部枚举量的形式）；不允许 `enum` 声明。这使编译器能够在 `enum` 被使用之前为每个 `enum` 选好底层类型。

但无法前置声明 `enum` 是有缺点的。最显著的恐怕是编译依赖（compilation dependency）的增加。再次考虑 `Status` 这个 `enum`：

```cpp
enum Status { good = 0,
              failed = 1,
              incomplete = 100,
              corrupt = 200,
              indeterminate = 0xFFFFFFFF
            };
```

这是那种很可能在整个系统中都用到的 `enum`，因而会被放进系统每一部分都依赖的头文件。如果这时引入一个新的状态值，

```cpp
enum Status { good = 0,
              failed = 1,
              incomplete = 100,
              corrupt = 200,
              audited = 500,
              indeterminate = 0xFFFFFFFF
            };
```

那么很可能整个系统都得重新编译，哪怕只有一个子系统——可能只有一个函数！——用到了这个新枚举量。这正是人们所痛恨的那类事情。也正是 C++11 中前置声明 `enum` 的能力所要消除的那类事情。例如，下面是一个完全合法的限定作用域的 `enum` 的声明，以及一个以它为形参的函数：

```cpp
enum class Status;                   // 前置声明
void continueProcessing(Status s);   // 使用前置声明的 enum
```

如果 `Status` 的定义被修改，包含这些声明的头文件无需重新编译。进一步说，如果 `Status` 被修改（例如增加 `audited` 枚举量），而 `continueProcessing` 的行为不受影响（例如因为 `continueProcessing` 并不使用 `audited`），那么 `continueProcessing` 的实现也无需重新编译。

但如果编译器需要在使用 `enum` 之前就得知它的大小，C++11 的 `enum` 又怎么能在 C++98 的 `enum` 做不到的情况下支持前置声明呢？答案很简单：限定作用域的 `enum` 的底层类型总是已知的，而未限定作用域的 `enum` 则可以由你指定底层类型。

默认情况下，限定作用域的 `enum` 的底层类型是 `int`：

```cpp
enum class Status;   // 底层类型是 int
```

如果默认值不适合你，可以覆盖它：

```cpp
enum class Status: std::uint32_t;   // Status 的底层类型是
                                    // std::uint32_t（来自
                                    // <cstdint>）
```

无论用哪种方式，编译器都知道限定作用域的 `enum` 中枚举量的大小。

要为未限定作用域的 `enum` 指定底层类型，做法与限定作用域的 `enum` 相同，其结果同样可以前置声明：

```cpp
enum Color: std::uint8_t;   // 未限定作用域的 enum 的前置声明；
                            // 底层类型是 std::uint8_t
```

底层类型说明也可以写在 `enum` 的定义上：

```cpp
enum class Status: std::uint32_t { good = 0,
                                   failed = 1,
                                   incomplete = 100,
                                   corrupt = 200,
                                   audited = 500,
                                   indeterminate = 0xFFFFFFFF
                                 };
```

鉴于限定作用域的 `enum` 避免了命名空间污染，也不会招惹毫无意义的隐式类型转换，那么听说至少有一种情形下未限定作用域的 `enum` 可能有用，你也许会感到惊讶。那就是在引用 C++11 的 `std::tuple` 中的字段时。例如，假设我们有一个 tuple，存放某社交网络网站上一位用户的名字、电子邮件地址和声望值：

```cpp
using UserInfo =                // 类型别名；见条款 9
  std::tuple<std::string,       // 名字
             std::string,       // 电子邮件
             std::size_t>;      // 声望
```

虽然注释点明了 tuple 的各个字段代表什么，但当你在另一个源文件里遇到下面这样的代码时，这大概没多大帮助：

```cpp
UserInfo uInfo;                 // tuple 类型的对象
…
auto val = std::get<1>(uInfo);  // 取得字段 1 的值
```

身为程序员，你有很多东西要记。真该指望你记住字段 1 对应的是用户的电子邮件地址吗？我想不该。用一个未限定作用域的 `enum` 把名字与字段编号关联起来，就免去了这份记性：

```cpp
enum UserInfoFields { uiName, uiEmail, uiReputation };
UserInfo uInfo;                          // 同前
…
auto val = std::get<uiEmail>(uInfo);     // 啊，取得电子邮件
                                         // 字段的值
```

使之可行的是从 `UserInfoFields` 到 `std::size_t` 的隐式转换，而这正是 `std::get` 所要求的类型。

用限定作用域的 `enum` 写出的对应代码则要啰嗦得多：

```cpp
enum class UserInfoFields { uiName, uiEmail, uiReputation };
UserInfo uInfo;                          // 同前
…
auto val =
  std::get<static_cast<std::size_t>(UserInfoFields::uiEmail)>
    (uInfo);
```

这种啰嗦可以靠写一个函数来削减：它接受一个枚举量，返回其对应的 `std::size_t` 值。但这有点棘手。`std::get` 是一个模板，你提供的值是模板实参（注意用的是尖括号，不是圆括号），所以那个把枚举量变换成 `std::size_t` 的函数必须在编译期产生结果。正如条款 15 所解释的，这意味着它必须是一个 `constexpr` 函数。

事实上，它真的应该是一个 `constexpr` 函数模板，因为它应当适用于任何种类的 `enum`。而既然要做这种泛化，我们也应当把返回类型泛化。我们不再返回 `std::size_t`，而是返回该 `enum` 的底层类型。底层类型可以通过 `std::underlying_type` 这个类型特征（type trait）取到。（关于类型特征的信息见条款 9。）最后，我们把它声明为 `noexcept`（见条款 14），因为我们知道它永远不会抛出异常。结果就是一个函数模板 `toUType`，它接受任意枚举量，并能以编译期常量（compile-time constant）的形式返回其值：

```cpp
template<typename E>
constexpr typename std::underlying_type<E>::type
toUType(E enumerator) noexcept
{
  return
    static_cast<typename
                std::underlying_type<E>::type>(enumerator);
}
```

在 C++14 中，`toUType` 可以通过把 `typename std::underlying_type<E>::type` 换成更简洁的 `std::underlying_type_t`（见条款 9）来简化：

```cpp
template<typename E>                        // C++14
constexpr std::underlying_type_t<E>
toUType(E enumerator) noexcept
{
  return static_cast<std::underlying_type_t<E>>(enumerator);
}
```

更简洁的 `auto` 返回类型（见条款 3）在 C++14 中同样可行：

```cpp
template<typename E>                        // C++14
constexpr auto
toUType(E enumerator) noexcept
{
  return static_cast<std::underlying_type_t<E>>(enumerator);
}
```

无论怎么写，`toUType` 都让我们可以这样访问 tuple 的字段：

```cpp
auto val = std::get<toUType(UserInfoFields::uiEmail)>(uInfo);
```

这仍然比使用未限定作用域的 `enum` 要多写一些，但它也避免了命名空间污染，以及涉及枚举量的无意转换。在很多情况下，你可能会认定：多敲几个字符是个合理的代价，换来的是避开一种枚举技术的种种陷阱——那种技术的年代，数字通信技术的最高成就还是 2400 波特的调制解调器。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - C++98 风格的枚举现在被称为未限定作用域的枚举。
    - 限定作用域的枚举的枚举量仅在 `enum` 内可见。它们只有通过强制转换才能转换成其他类型。
    - 限定作用域和未限定作用域的枚举都支持指定底层类型。限定作用域的 `enum` 的默认底层类型是 `int`。未限定作用域的 `enum` 没有默认底层类型。
    - 限定作用域的枚举总是可以前置声明。未限定作用域的枚举只有在其声明指定了底层类型时才可以前置声明。
