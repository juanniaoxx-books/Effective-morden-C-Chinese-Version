# 条款 11　优先选用删除函数，而非 private 未定义函数 {#emc-11}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 11</div>
<div class="chap-meta"><span>约 2043 字</span><span>阅读约 5 分钟</span><span>11 个代码块</span></div>

!!! abstract "本条要点"
    想禁止别的开发者调用某个函数，C++98 的做法是把它声明为 `private` 且不予定义：类外调用会被访问权限挡住，类内或 `friend` 中的误用则要等到链接期才失败。C++11 的删除函数（deleted function）做得更彻底：任何函数都能被删除，误用一律在编译期报错，非成员函数和模板特化也不例外。删除函数按惯例声明为 `public`，这样误用时编译器给出的错误信息也更贴切。

如果你向别的开发者提供代码，并且想阻止他们调用某个特定的函数，通常的做法就是干脆不声明这个函数。没有函数声明，就没有函数可调用。简单得很。但有时 C++ 会替你声明函数，而如果你想阻止客户调用那些函数，事情就不再那么简单了。

这种情形只出现在「特殊成员函数」（special member function）上，也就是 C++ 在需要时自动生成的成员函数。条款 17 会详细讨论这些函数，但眼下我们只关心拷贝构造函数和拷贝赋值运算符。本章在很大程度上讨论的是 C++98 中那些已被 C++11 更好做法取代的常见做法，而在 C++98 中，如果你想抑制某个成员函数的使用，那个函数几乎总是拷贝构造函数、赋值运算符，或者两者兼有。

C++98 中阻止使用这些函数的做法是：把它们声明为 `private` 且不予定义。例如，在 C++ 标准库 iostreams 层次结构的根基附近，有一个类模板 `basic_ios`。所有 istream 和 ostream 类都（可能间接地）继承自这个类。拷贝 istream 和 ostream 是不可取的，因为这类操作究竟该做什么实在不清楚。举例来说，一个 `istream` 对象表示一个输入值流，其中有些值可能已经被读取，有些值则可能稍后被读取。如果要拷贝一个 istream，那是否意味着既要拷贝所有已经读过的值，又要拷贝所有将来会被读到的值？对付这类问题最省事的办法，就是定义得它们根本不存在。禁止流的拷贝正是这么做的。为了让 istream 和 ostream 类不可拷贝，C++98 中的 `basic_ios` 是这样规定的（连同注释）：

```cpp
template <class charT, class traits = char_traits<charT> >
class basic_ios : public ios_base {
public:
  …
private:
  basic_ios(const basic_ios& );             // 未定义
  basic_ios& operator=(const basic_ios&);   // 未定义
};
```

把这些函数声明为 `private`，就阻止了客户调用它们。而故意不给它们定义，则意味着：如果仍有能访问它们的代码（即类的成员函数或 `friend`）使用了它们，链接会因为缺少函数定义而失败。

在 C++11 中，有更好的办法达到基本相同的效果：用「`= delete`」把拷贝构造函数和拷贝赋值运算符标记为删除函数（deleted function）。下面是 C++11 中 `basic_ios` 相应部分的写法：

```cpp
template <class charT, class traits = char_traits<charT> >
class basic_ios : public ios_base {
public:
  …
  basic_ios(const basic_ios& ) = delete;
  basic_ios& operator=(const basic_ios&) = delete;
  …
};
```

删除这些函数与把它们声明为 `private` 之间的差别，看起来也许只是风尚问题，但这里面的实质比你想的要多。删除函数不可被以任何方式使用，所以即使代码位于成员函数和 `friend` 函数之中，只要它试图拷贝 `basic_ios` 对象，就无法编译。这比 C++98 的行为有所改进——在那里，这种不当用法要到链接期才能被诊断出来。

按惯例，删除函数声明为 `public`，而不是 `private`。这是有理由的。当客户代码试图使用某个成员函数时，C++ 先检查可访问性，再检查删除状态。当客户代码试图使用一个被删除的 `private` 函数时，一些编译器只会抱怨该函数是 `private` 的，尽管该函数的可访问性其实并不影响它能否被使用。在修改遗留代码、用删除函数取代「private 且未定义」的成员函数时，这一点值得记住，因为把新函数设为 `public` 通常会带来更好的错误信息。

删除函数的一个重要优势是：任何函数都可以被删除，而只有成员函数才能是 `private` 的。例如，假设我们有一个非成员函数，它接受一个整数，并返回这个数是不是幸运数字：

```cpp
bool isLucky(int number);
```

C++ 的 C 家世意味着，几乎任何可以被看成有几分像数值的类型都会隐式转换成 `int`，但一些能够编译通过的调用可能毫无意义：

```cpp
if (isLucky('a')) …        // 'a' 是幸运数字吗？
if (isLucky(true)) …       // "true" 是吗？
if (isLucky(3.5)) …        // 我们该先截断成 3
                           // 再检查幸运与否吗？
```

如果幸运数字真的必须是整数，我们希望这类调用无法编译。

要做到这一点，办法之一是为我们想过滤掉的类型创建删除的重载：

```cpp
bool isLucky(int number);          // 原函数
bool isLucky(char) = delete;       // 拒绝 char
bool isLucky(bool) = delete;       // 拒绝 bool
bool isLucky(double) = delete;     // 拒绝 double 和
                                   // float
```

（`double` 重载上的注释说 `double` 和 `float` 都会被拒绝，这也许会让你意外，但只要你想起：在把 `float` 转换成 `int` 还是转换成 `double` 之间做选择时，C++ 偏爱转换成 `double`，你的意外就会消散。因此用一个 `float` 调用 `isLucky` 会调用 `double` 重载，而不是 `int` 重载。嗯，它会试图这么做。该重载已被删除这一事实，会使这次调用无法编译。）

虽然删除函数无法被使用，它们却仍是你程序的一部分。因此，它们会被计入重载决议。这就是为什么有了上面那些删除函数声明之后，那些不可取的 `isLucky` 调用会被拒绝：

```cpp
if (isLucky('a')) …        // 错误！调用了删除函数
if (isLucky(true)) …       // 错误！
if (isLucky(3.5f)) …       // 错误！
```

删除函数还能玩出另一个花招（`private` 成员函数玩不了），就是阻止使用那些本应被禁用的模板实例化。例如，假设你需要一个处理内建指针的模板（尽管第 4 章建议优先选用智能指针而非裸指针）：

```cpp
template<typename T>
void processPointer(T* ptr);
```

指针的世界里有两个特例。一个是 `void*` 指针，因为没有办法解引用它们、没有办法递增或递减它们，如此等等。另一个是 `char*` 指针，因为它们通常表示指向 C 风格字符串的指针，而不是指向单个字符的指针。这些特例常常需要特殊处理，而就 `processPointer` 模板而言，我们假定正确的处理方式是拒绝以这些类型进行的调用。也就是说，不应当能用 `void*` 或 `char*` 指针调用 `processPointer`。

这很容易强制实现。把那些实例化删掉就行了：

```cpp
template<>
void processPointer<void>(void*) = delete;
template<>
void processPointer<char>(char*) = delete;
```

既然用 `void*` 或 `char*` 调用 `processPointer` 是无效的，那么用 `const` `void*` 或 `const` `char*` 调用它多半也无效，所以那些实例化通常也需要删除：

```cpp
template<>
void processPointer<const void>(const void*) = delete;
template<>
void processPointer<const char>(const char*) = delete;
```

如果你真想彻底一点，还会把 `const` `volatile` `void*` 和 `const` `volatile` `char*` 的重载也删掉，然后着手处理指向其他标准字符类型的指针的重载：`std::wchar_t`、`std::char16_t` 和 `std::char32_t`。

有趣的是，如果你有一个类内的函数模板，想按经典 C++98 惯例把某些实例化声明为 `private` 来禁用它们，那是做不到的，因为不可能给成员函数模板的特化指定与主模板不同的访问级别。举例来说，如果 `processPointer` 是 `Widget` 内的成员函数模板，而你想禁用针对 `void*` 指针的调用，下面这种写法就是 C++98 的路数，只不过它编译不过：

```cpp
class Widget {
public:
  …
  template<typename T>
  void processPointer(T* ptr)
  { … }
private:
  template<>                        // 错误！
  void processPointer<void>(void*);
};
```

问题在于：模板特化必须写在命名空间作用域，而不是类作用域。这个问题对删除函数不会出现，因为删除函数不需要不同的访问级别。它们可以在类外（也就是在命名空间作用域）被删除：

```cpp
class Widget {
public:
  …
  template<typename T>
  void processPointer(T* ptr)
  { … }
  …
};
template<>                                          // 仍然是
void Widget::processPointer<void>(void*) = delete;   // public，
                                                    // 但已被删除
```

事实是，C++98 中把函数声明为 `private` 且不予定义的做法，其实是在试图实现 C++11 的删除函数真正能做到的事。作为一种模拟，C++98 的做法不如真货。它在类外行不通，在类内也不总是行得通，而当它确实行得通时，可能要到链接期才起作用。所以，还是坚持用删除函数吧。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 优先选用删除函数，而非 private 未定义的函数。
    - 任何函数都可以被删除，包括非成员函数和模板实例化。
