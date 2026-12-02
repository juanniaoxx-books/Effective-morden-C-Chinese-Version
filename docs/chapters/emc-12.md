# 条款 12　为要覆盖的函数声明 override {#emc-12}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 12</div>
<div class="chap-meta"><span>约 2484 字</span><span>阅读约 6 分钟</span><span>14 个代码块</span></div>

!!! abstract "本条要点"
    派生类里写一个「看起来像覆盖」的函数，只要签名有一点出入——const 性、形参类型、引用限定符，乃至基类函数忘了写 `virtual`——它就变成了一个全新的函数，而编译器往往一声不吭。C++11 让你在函数声明末尾写 `override`，把「我要覆盖」这个意图交给编译器核对，写错就报错，改动基类虚函数签名时也能立刻看出牵连范围。本条还讲解了成员函数的引用限定符，以及如何用它让 `data()` 这类访问函数在右值对象上返回右值。

C++ 中面向对象编程的世界围绕类、继承和虚函数转。这个世界里最基本的观念之一是：派生类中虚函数的实现会覆盖（override）其基类对应物的实现。因此，意识到虚函数覆盖竟如此容易出错，实在令人沮丧。几乎可以说，语言的这一部分在设计时仿佛认为：墨菲定律不仅应当被遵守，而且应当被尊崇。

由于「覆盖」听起来很像「重载」，其实两者毫无关系，让我先把话说清楚：虚函数覆盖正是使我们能够通过基类接口调用派生类函数的那件事：

```cpp
class Base {
public:
  virtual void doWork();        // 基类虚函数
  …
};
class Derived: public Base {
public:
  virtual void doWork();        // 覆盖 Base::doWork
  …                             //（此处的 "virtual"
};                              //  是可选的）
std::unique_ptr<Base> upb =     // 创建指向派生类对象的
  std::make_unique<Derived>();  // 基类指针；关于
                                // std::make_unique 的信息
…                               // 见条款 21
upb->doWork();                  // 通过基类指针调用
                                // doWork；被调用的是
                                // 派生类函数
```

要发生覆盖，必须满足若干要求：

- 基类函数必须是虚函数。

- 基类和派生类的函数名必须相同（析构函数除外）。

- 基类和派生类函数的形参类型必须相同。

- 基类和派生类函数的 const 性必须相同。

- 基类和派生类函数的返回类型和异常规范（exception specification）必须兼容。

在这些 C++98 中就已存在的约束之外，C++11 又加了一条：

- 函数的引用限定符（reference qualifier）必须相同。成员函数的引用限定符是 C++11 中较少宣传的特性之一，所以如果你从未听说过它们，不必惊讶。它们使你能把成员函数的使用限制在左值上，或限制在右值上。成员函数不需要是虚函数也能使用它们：

```cpp
class Widget {
public:
  …
  void doWork() &;     // doWork 的这个版本仅在
                       // *this 是左值时适用
  void doWork() &&;    // doWork 的这个版本仅在
};                     // *this 是右值时适用
…
Widget makeWidget();   // 工厂函数（返回右值）
Widget w;              // 普通对象（左值）
…
w.doWork();            // 调用针对左值的 Widget::doWork
                       //（即 Widget::doWork &）
makeWidget().doWork(); // 调用针对右值的 Widget::doWork
                       //（即 Widget::doWork &&）
```

关于带引用限定符的成员函数，我稍后还会多说一些，但眼下只需注意：如果基类中的虚函数带引用限定符，那么派生类对该函数的覆盖必须带有完全相同的引用限定符。如果不带，所声明的函数仍会存在于派生类中，但它们不会覆盖基类中的任何东西。

所有这些覆盖要求意味着，小错误能造成大差别。含有覆盖错误的代码通常是合法的，但它的含义并非你所愿。因此你不能指望编译器在你做错时提醒你。举例来说，下面的代码完全合法，乍一看也合情合理，但它里面没有任何虚函数覆盖——没有一个派生类函数与某个基类函数绑在一起。你能找出每一处的问题所在吗，也就是，每个派生类函数为什么没有覆盖同名的基类函数？

```cpp
class Base {
public:
  virtual void mf1() const;
  virtual void mf2(int x);
  virtual void mf3() &;
  void mf4() const;
};
class Derived: public Base {
public:
  virtual void mf1();
  virtual void mf2(unsigned int x);
  virtual void mf3() &&;
  void mf4() const;
};
```

需要点提示吗？

- `mf1` 在 `Base` 中声明为 `const`，在 `Derived` 中则不是。

- `mf2` 在 `Base` 中接受 `int`，在 `Derived` 中接受 `unsigned int`。

- `mf3` 在 `Base` 中带左值限定符，在 `Derived` 中带右值限定符。

- `mf4` 在 `Base` 中未声明为 `virtual`。

你也许想：「嘿，实践中这些东西会引出编译器警告，所以我不必担心。」也许如此。但也许不尽然。在我测试过的两个编译器上，这段代码被毫无怨言地接受了，而且是在打开全部警告的情况下。（其他编译器对其中一些问题给出了警告，但并非所有问题都给了。）

因为正确声明派生类覆盖很重要，却又很容易做错，C++11 给了你一个办法，可以明确表示某个派生类函数应当覆盖基类版本：把它声明为 `override`。把这个办法用到上面的例子上，得到的派生类就是：

```cpp
class Derived: public Base {
public:
  virtual void mf1() override;
  virtual void mf2(unsigned int x) override;
  virtual void mf3() && override;
  virtual void mf4() const override;
};
```

这当然编译不过，因为这样写之后，编译器会对所有与覆盖有关的问题发牢骚。这正是你想要的结果，也正是你应当把所有覆盖函数都声明为 `override` 的原因。

使用 `override` 而又能编译通过的那份代码看起来是这样（假定目标是让 `Derived` 中的所有函数都覆盖 `Base` 中的虚函数）：

```cpp
class Base {
public:
  virtual void mf1() const;
  virtual void mf2(int x);
  virtual void mf3() &;
  virtual void mf4() const;
};
class Derived: public Base {
public:
  virtual void mf1() const override;
  virtual void mf2(int x) override;
  virtual void mf3() & override;
  void mf4() const override;      // 加上 "virtual" 也行，
};                                // 但没必要
```

注意，在这个例子里，让事情能正常工作的一部分功夫在于把 `Base` 中的 `mf4` 声明为虚函数。大多数与覆盖有关的错误出现在派生类中，但基类里同样可能出错。

在所有派生类覆盖上都使用 `override` 的策略，不只是能让编译器告诉你哪些「本想覆盖」的函数其实没有覆盖任何东西。如果你在考虑改动基类中某个虚函数的签名，它还能帮你掂量改动的后果。如果派生类到处都用了 `override`，你只要改掉签名、重新编译整个系统，看看自己造成了多大破坏（也就是有多少派生类编译失败），然后决定这处签名改动是否值得这份麻烦。没有 `override`，你就只能指望自己有一套周全的单元测试，因为正如我们所见，那些本应覆盖基类函数、实际却没有覆盖的派生类虚函数，未必会引起编译器的诊断。

C++ 一直都有各种关键字，但 C++11 引入了两个语境关键字（contextual keyword）：`override` 和 `final`。^2 这些关键字的特点是：它们是保留的，但只在特定语境中保留。就 `override` 而言，只有当它出现在成员函数声明的末尾时，才具有保留的含义。这意味着，如果你有已经在使用 `override` 这个名字的遗留代码，不必为 C++11 改动它：

```cpp
class Warning {        // 可能来自 C++98 的遗留类
public:
  …
  void override();     // 在 C++98 和 C++11 中都合法
  …                    //（且含义相同）
};
```

> ^2 把 `final` 用在虚函数上，就禁止该函数在派生类中被覆盖。`final` 也可以用在类上，此时该类被禁止用作基类。

关于 `override`，要说的就这些，但关于成员函数的引用限定符，要说的还没完。我先前答应过稍后提供更多信息，现在就是「稍后」。

如果我们想写一个只接受左值实参的函数，就声明一个非 `const` 的左值引用形参：

```cpp
void doSomething(Widget& w);   // 只接受左值 Widget
```

如果我们想写一个只接受右值实参的函数，就声明一个右值引用形参：

```cpp
void doSomething(Widget&& w);  // 只接受右值 Widget
```

成员函数的引用限定符不过是使你能对调用该成员函数的那个对象——即 `*this`——做出同样的区分。它与成员函数声明末尾的 `const` 精确类似：那个 `const` 表示调用该成员函数的对象（即 `*this`）是 `const`。

对带引用限定的成员函数的需求并不常见，但确实会出现。例如，假设我们的 `Widget` 类有一个 `std::vector` 数据成员，而我们提供一个访问函数，让客户直接访问它：

```cpp
class Widget {
public:
  using DataType = std::vector<double>;   // 关于 "using" 的
  …                                       // 信息见条款 9
  DataType& data() { return values; }
  …
private:
  DataType values;
};
```

这远不是世上封装得最好的设计，但先把它放在一边，考虑下面这段客户代码里会发生什么：

```cpp
Widget w;
…
auto vals1 = w.data();   // 把 w.values 拷贝进 vals1
```

`Widget::data` 的返回类型是左值引用（准确地说，是 `std::vector<double>&`），而由于左值引用按定义就是左值，我们是在用一个左值初始化 `vals1`。因此 `vals1` 是从 `w.values` 拷贝构造而来的，正如注释所说。

现在假设我们有一个创建 `Widget` 的工厂函数，

```cpp
Widget makeWidget();
```

而我们想用一个变量来初始化 `makeWidget` 返回的那个 `Widget` 内部的 `std::vector`：

```cpp
auto vals2 = makeWidget().data();   // 把 Widget 内部的
                                    // values 拷贝进 vals2
```

同样，`Widgets::data` 返回的是左值引用；同样，这个左值引用是个左值；所以同样，我们的新对象（`vals2`）是从 `Widget` 内部的 `values` 拷贝构造而来的。不过这一次，那个 `Widget` 是 `makeWidget` 返回的临时对象（也就是一个右值），所以拷贝它内部的 `std::vector` 纯属浪费时间。移动它本会更好，但由于 `data` 返回的是左值引用，C++ 的规则要求编译器生成拷贝的代码。（通过所谓的「as-if 规则」，还有一些回旋余地，但若指望编译器找到利用它的门道，那你就太傻了。）

我们需要的是一种办法，用来指明当 `data` 在右值 `Widget` 上被调用时，结果也应当是右值。用引用限定符为左值和右值 `Widget` 重载 `data`，就能做到这一点：

```cpp
class Widget {
public:
  using DataType = std::vector<double>;
  …
  DataType& data() &              // 对左值 Widget，
  { return values; }              // 返回左值
  DataType data() &&              // 对右值 Widget，
  { return std::move(values); }   // 返回右值
  …
private:
  DataType values;
};
```

注意两个 `data` 重载的返回类型并不相同。左值引用重载返回左值引用（即左值），右值引用重载返回临时对象（即右值）。这意味着客户代码现在的行为一如我们所愿：

```cpp
auto vals1 = w.data();              // 调用 Widget::data 的
                                    // 左值重载，拷贝构造
                                    // vals1
auto vals2 = makeWidget().data();   // 调用 Widget::data 的
                                    // 右值重载，移动构造
                                    // vals2
```

这当然很好，但别让这个圆满结局的暖意把你从本条真正的要点上引开。那个要点是：每当你在派生类中声明一个意在覆盖基类虚函数的函数时，务必把它声明为 `override`。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 为要覆盖的函数声明 `override`。
    - 成员函数的引用限定符使你能区别对待左值对象和右值对象（`*this`）。
