# 条款 34　优先选用 lambda，而非 std::bind {#emc-34}

<div class="chap-en">卷二《Effective Modern C++》 · 第 6 章 Lambda 表达式 · Item 34</div>
<div class="chap-meta"><span>约 2800 字</span><span>阅读约 7 分钟</span><span>26 个代码块</span></div>

!!! abstract "本条要点"
    C++11 引入 lambda 之后，`std::bind` 几乎总是较差的选择：前者更易读、表达力更强，而且往往能被编译器更好地内联。`std::bind` 的占位符魔法、表达式求值时机的陷阱、重载函数名带来的歧义，以及实参保存与传递方式的不透明，都让代码更难理解、更难维护。只有在 C++11 中模拟移动捕获，或绑定带有模板化函数调用运算符的对象时，`std::bind` 才值得一提；到了 C++14，它已没有合理的使用场景。

`std::bind` 是 C++98 中 `std::bind1st` 与 `std::bind2nd` 在 C++11 里的后继者，不过，非正式地说，它从 2005 年起就已经是标准库的一部分了。那一年，标准委员会采纳了一份称为 TR1 的文件，其中就包含 `bind` 的规范。（在 TR1 中，`bind` 位于另一个命名空间，所以它写作 `std::tr1::bind` 而不是 `std::bind`，并且若干接口细节也不相同。）这段历史意味着，有些程序员使用 `std::bind` 已有十年甚至更久的经验。如果你正是其中一员，你也许不愿放弃这个一直用得顺手的工具。这可以理解，但在这个问题上，改变是件好事，因为在 C++11 中，lambda 几乎总是比 `std::bind` 更好的选择。到了 C++14，支持 lambda 的理由不只是更强，而是无懈可击。

本条假定你熟悉 `std::bind`。如果你不熟悉，最好先对它有个基本了解再往下读。无论如何，这样的了解都值得拥有，因为你永远不知道自己什么时候会在必须阅读或维护的代码库里碰到 `std::bind` 的用法。

与条款 32 中一样，我把 `std::bind` 返回的函数对象称为 bind 对象（bind object）。

优先选用 lambda 而非 `std::bind` 的最重要理由，是 lambda 更易读。例如，假设我们有一个用来设置声音警报（audible alarm）的函数：

```cpp
// 时间点的 typedef（语法见条款 9）
using Time = std::chrono::steady_clock::time_point;
// "enum class" 见条款 10
enum class Sound { Beep, Siren, Whistle };
// 时长的 typedef
using Duration = std::chrono::steady_clock::duration;
// 在时刻 t，发出声音 s，持续时长 d
void setAlarm(Time t, Sound s, Duration d);
```

再假设在程序的某个位置，我们已经确定需要这样一个警报：它在设定后一小时响起，并持续 30 秒。不过，警报用哪种声音仍未确定。我们可以写一个 lambda 来改造 `setAlarm` 的接口，使得只需指定声音：

```cpp
// setSoundL（"L" 代表 "lambda"）是一个函数对象，
// 用于为在设定一小时后响起、持续 30 秒的警报指定声音
auto setSoundL =
  [](Sound s)
  {
    // 无需限定即可使用 std::chrono 组件
    using namespace std::chrono;
    setAlarm(steady_clock::now() + hours(1),   // 警报在一小时后
             s,                                // 响起，持续
             seconds(30));                     // 30 秒
  };
```

我在 lambda 内部高亮了对 `setAlarm` 的调用。这是一次看起来普普通通的函数调用，即便是 lambda 经验不多的读者，也能看出传给 lambda 的形参 `s` 被当作实参传给了 `setAlarm`。

在 C++14 中，我们可以借助建立在 C++11 用户定义字面量支持之上的秒（`s`）、毫秒（`ms`）、小时（`h`）等标准后缀，来精简这段代码。这些后缀实现在 `std::literals` 命名空间中，因此上面的代码可以改写如下：

```cpp
auto setSoundL =
  [](Sound s)
  {
    using namespace std::chrono;
    using namespace std::literals;                 // C++14 后缀
    setAlarm(steady_clock::now() + 1h,   // C++14，但与
             s,                          // 上面的含义
             30s);                       // 相同
  };
```

下面是我们编写对应的 `std::bind` 调用的第一次尝试。它有一个我们稍后就会修正的错误，但正确的代码更复杂，而且即便是这个简化版本，也暴露出了一些重要问题：

```cpp
using namespace std::chrono;              // 同上
using namespace std::literals;
using namespace std::placeholders;        // 使用 "_1" 所需
auto setSoundB =                          // "B" 代表 "bind"
  std::bind(setAlarm,
            steady_clock::now() + 1h,     // 不正确！见下文
            _1,
            30s);
```

我本想和在 lambda 中那样，在这里也高亮对 `setAlarm` 的调用，但这里根本没有调用可供高亮。这段代码的读者只能自己知道：调用 `setSoundB` 会用传给 `std::bind` 的时间与时长去调用 `setAlarm`。对不知就里的人来说，占位符「`_1`」基本上就是魔法；但即便是行家，也必须把该占位符里的数字在心里映射到它在 `std::bind` 形参列表中的位置，才能明白：对 `setSoundB` 的调用中的第一个实参，被传给了 `setAlarm` 的第二个形参。这个实参的类型在 `std::bind` 调用中并未指明，所以读者不得不去查阅 `setAlarm` 的声明，才能确定该往 `setSoundB` 里传什么类型的实参。

但正如我所说，这段代码并不完全正确。在 lambda 中，很清楚「`steady_clock::now()` + `1h`」这个表达式是 `setAlarm` 的一个实参。它会在 `setAlarm` 被调用时求值。这很合理：我们希望警报在调用 `setAlarm` 一小时后响起。然而在 `std::bind` 调用中，「`steady_clock::now()` + `1h`」是作为 `std::bind` 的实参传入的，而不是传给 `setAlarm`。这意味着该表达式会在 `std::bind` 被调用时求值，其求得的时间会被存进所生成的 bind 对象内部。结果是，警报将被设成在调用 `std::bind` 一小时后响起，而不是在调用 `setAlarm` 一小时后响起！

要修正这个问题，就得让 `std::bind` 把这个表达式的求值推迟到 `setAlarm` 被调用时进行，而办法就是在第一个 `std::bind` 调用中再嵌套一个 `std::bind` 调用：

```cpp
auto setSoundB =
  std::bind(setAlarm,
            std::bind(std::plus<>(), steady_clock::now(), 1h),
            _1,
            30s);
```

如果你熟悉 C++98 中的 `std::plus` 模板，可能会惊讶地发现：这段代码在尖括号之间没有指定任何类型，也就是说，代码里写的是「`std::plus`<>」而不是「`std::plus`<`type`>」。在 C++14 中，标准运算符模板的模板类型实参通常可以省略，所以这里无需提供。C++11 没有这种特性，因此与那个 lambda 等价的 C++11 版 `std::bind` 是这样的：

```cpp
using namespace std::chrono;              // 同上
using namespace std::placeholders;
auto setSoundB =
  std::bind(setAlarm,
            std::bind(std::plus<steady_clock::time_point>(),
                      steady_clock::now(),
                      hours(1)),
            _1,
            seconds(30));
```

如果到这时你还不觉得 lambda 诱人得多，那你大概该去查查视力了。

当 `setAlarm` 被重载时，新的问题就出现了。假设有一个接受第四个形参、用于指定警报音量的重载版本：

```cpp
enum class Volume { Normal, Loud, LoudPlusPlus };
void setAlarm(Time t, Sound s, Duration d, Volume v);
```

lambda 仍像以前一样工作，因为重载决议（overload resolution）会选择 `setAlarm` 的三实参版本：

```cpp
auto setSoundL =                          // 同前
  [](Sound s)
  {
    using namespace std::chrono;
    setAlarm(steady_clock::now() + 1h,    // 没问题，调用
             s,                           // setAlarm 的
             30s);                        // 三实参版本
  };
```

另一方面，`std::bind` 调用现在则无法通过编译：

```cpp
auto setSoundB =                          // 错误！哪个
  std::bind(setAlarm,                     // setAlarm？
            std::bind(std::plus<>(),
                      steady_clock::now(),
                      1h),
            _1,
            30s);
```

问题在于，编译器无法确定应该把两个 `setAlarm` 函数中的哪一个传给 `std::bind`。它拿到的只是一个函数名，而仅凭名字是有歧义的。

要让这个 `std::bind` 调用通过编译，必须把 `setAlarm` 转换成正确的函数指针类型：

```cpp
using SetAlarm3ParamType = void(*)(Time t, Sound s, Duration d);
auto setSoundB =                          // 现在
  std::bind(static_cast<SetAlarm3ParamType>(setAlarm),   // 可以了
            std::bind(std::plus<>(),
                      steady_clock::now(),
                      1h),
            _1,
            30s);
```

但这又引出了 lambda 与 `std::bind` 之间的另一个差别。在 `setSoundL` 的函数调用运算符（即该 lambda 的闭包类的函数调用运算符）内部，对 `setAlarm` 的调用是一次普通的函数调用，编译器可以按通常方式将其内联：

```cpp
setSoundL(Sound::Siren);   // setAlarm 的函数体
                           // 很可能在此处被内联
```

然而，`std::bind` 的调用传给它的只是一个指向 `setAlarm` 的函数指针，这意味着在 `setSoundB` 的函数调用运算符（即该 bind 对象的函数调用运算符）内部，对 `setAlarm` 的调用是通过函数指针进行的。编译器不太可能内联经由函数指针进行的函数调用，也就是说，通过 `setSoundB` 对 `setAlarm` 的调用，比通过 `setSoundL` 的调用更不容易被完全内联：

```cpp
setSoundB(Sound::Siren);   // setAlarm 的函数体
                           // 在此处被内联的可能性较小
```

因此，使用 lambda 有可能比使用 `std::bind` 生成更快的代码。

`setAlarm` 的例子只涉及一次简单的函数调用。如果你想做更复杂的事情，天平会进一步倒向 lambda。例如，考虑下面这个 C++14 的 lambda，它返回其实参是否介于一个最小值（`lowVal`）与一个最大值（`highVal`）之间，其中 `lowVal` 与 `highVal` 是局部变量：

```cpp
auto betweenL =
  [lowVal, highVal]
  (const auto& val)                            // C++14
  { return lowVal <= val && val <= highVal; };
```

`std::bind` 也能表达同样的意思，但这一构造堪称「靠代码晦涩来保住饭碗」的范例：

```cpp
using namespace std::placeholders;             // 同上
auto betweenB =
  std::bind(std::logical_and<>(),                                    // C++14
            std::bind(std::less_equal<>(), lowVal, _1),
            std::bind(std::less_equal<>(), _1, highVal));
```

在 C++11 中，我们必须指定想要比较的类型，于是 `std::bind` 调用会变成这样：

```cpp
auto betweenB =                                // C++11 版
  std::bind(std::logical_and<bool>(),
            std::bind(std::less_equal<int>(), lowVal, _1),
            std::bind(std::less_equal<int>(), _1, highVal));
```

当然，在 C++11 中 lambda 不能接受 `auto` 形参，所以它也不得不选定一个类型：

```cpp
auto betweenL =                                // C++11 版
  [lowVal, highVal]
  (int val)
  { return lowVal <= val && val <= highVal; };
```

无论哪种写法，我想我们都能同意：lambda 版本不仅更短，而且更好理解、更好维护。

前面我提到，对于 `std::bind` 经验不多的人，它的占位符（如 `_1`、`_2` 等）基本上就是魔法。但不透明的并不只是占位符的行为。假设我们有一个函数，用来创建 `Widget` 的压缩副本：

```cpp
enum class CompLevel { Low, Normal, High };    // 压缩等级
Widget compress(const Widget& w,               // 生成 w 的
                CompLevel lev);                // 压缩副本
```

同时，我们想要创建一个函数对象，好让我们可以指定某个特定的 `Widget` `w` 应被压缩到什么程度。下面这次 `std::bind` 的使用就会创建这样一个对象：

```cpp
Widget w;
using namespace std::placeholders;
auto compressRateB = std::bind(compress, w, _1);
```

现在，当我们把 `w` 传给 `std::bind` 时，它必须被保存起来，以供稍后调用 `compress` 时使用。它保存在对象 `compressRateB` 内部，但它究竟是怎么保存的——按值还是按引用？这会有区别，因为如果在调用 `std::bind` 之后、调用 `compressRateB` 之前 `w` 被修改了，按引用保存 `w` 会反映出这些改动，而按值保存则不会。

答案是它按值保存[^1]，但想知道这一点，唯一的办法是记住 `std::bind` 的工作方式；在 `std::bind` 调用中没有任何迹象表明这一点。与之相对的是 lambda 的做法：在那里，`w` 是按值捕获还是按引用捕获，是明明白白写出来的：

```cpp
auto compressRateL =                     // w 按值捕获；
  [w](CompLevel lev)                     // lev 按值
  { return compress(w, lev); };          // 传递
```

实参如何传给 lambda 同样一目了然。这里很清楚，形参 `lev` 是按值传递的。因此：

```cpp
compressRateL(CompLevel::High);          // 实参按值
                                         // 传递
```

但在对 `std::bind` 所生成的对象的调用中，实参又是如何传递的呢？

```cpp
compressRateB(CompLevel::High);          // 实参是如何
                                         // 传递的？
```

同样，唯一的办法是记住 `std::bind` 的工作方式。（答案是：传给 bind 对象的所有实参都按引用传递，因为这类对象的函数调用运算符使用了完美转发（perfect forwarding）。）

那么，与 lambda 相比，使用 `std::bind` 的代码可读性更差、表达力更弱，而且可能效率更低。在 C++14 中，`std::bind` 已没有合理的使用场景。不过在 C++11 中，`std::bind` 在两种受限情形下仍站得住脚：

- 移动捕获（move capture）。C++11 的 lambda 不提供移动捕获，但可以用 lambda 与 `std::bind` 的组合来模拟。细节请参阅条款 32，那里还说明：在 C++14 中，lambda 对初始化捕获（init capture）的支持消除了这种模拟的需要。

- 多态函数对象（polymorphic function object）。由于 bind 对象上的函数调用运算符使用完美转发，它可以接受任意类型的实参（受条款 30 中描述的完美转发的限制）。当你想要绑定一个带有模板化函数调用运算符的对象时，这会很有用。例如，给定下面这个类，

```cpp
class PolyWidget {
public:
  template<typename T>
  void operator()(const T& param);
  …
};
```

`std::bind` 可以这样绑定一个 `PolyWidget`：

```cpp
PolyWidget pw;
auto boundPW = std::bind(pw, _1);
```

随后 `boundPW` 就能用不同类型的实参来调用：

```cpp
boundPW(1930);         // 把 int 传给
                       // PolyWidget::operator()
boundPW(nullptr);      // 把 nullptr 传给
                       // PolyWidget::operator()
boundPW("Rosebud");    // 把字符串字面量传给
                       // PolyWidget::operator()
```

用 C++11 的 lambda 无法做到这一点。不过在 C++14 中，借助带 `auto` 形参的 lambda 就能轻松实现：

```cpp
auto boundPW = [pw](const auto& param)         // C++14
               { pw(param); };
```

当然，这些都是边缘情形，而且它们还是转瞬即逝的边缘情形，因为支持 C++14 lambda 的编译器正日益普遍。

2005 年 `bind` 被非正式地加入 C++ 时，相对于它 1998 年的那些前身是巨大的改进。然而，C++11 引入 lambda 支持之后，`std::bind` 几乎变得过时；而到了 C++14，它已经根本没有好的使用场景了。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - lambda 比 `std::bind` 更易读、表达力更强，而且可能更高效。
    - 仅在 C++11 中，`std::bind` 对于实现移动捕获，或绑定带有模板化函数调用运算符的对象，可能有用。

[^1]: `std::bind` 总是拷贝它的实参，但调用方可以对实参施加 `std::ref`，从而达到「按引用保存该实参」的效果。例如，下面这段代码

    ```cpp
    auto compressRateB = std::bind(compress, std::ref(w), _1);
    ```

    的结果就是：`compressRateB` 表现得就像持有 `w` 的引用，而不是一份副本。
