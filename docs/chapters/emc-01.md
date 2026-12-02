# 条款 1　理解模板类型推导 {#emc-01}

<div class="chap-en">卷二《Effective Modern C++》 · 第 1 章 类型推导 · Item 1</div>
<div class="chap-meta"><span>约 3551 字</span><span>阅读约 8 分钟</span><span>25 个代码块</span></div>

!!! abstract "本条要点"
    模板类型推导（template type deduction）是 `auto` 的基础，也是理解现代 C++ 类型系统的起点。编译器用实参同时推导出 `T` 与 `ParamType` 两个类型，前者不仅取决于实参的类型，还取决于 `ParamType` 的形式。本条按 `ParamType` 是指针或引用、是万能引用、还是既非指针也非引用，分三种情形给出推导规则，并说明数组与函数名退化为指针的例外。

当复杂系统的使用者既不了解它的工作方式，又对它的表现感到满意时，这很能说明这个系统的设计水平。以此为标准，C++ 的模板类型推导取得了巨大的成功。数以百万计的程序员把实参传给模板函数，结果完全令人满意，尽管其中许多人若被要求描述这些函数所用的类型是如何推导出来的，大概只能说出个模糊的大概。

如果这些人里就有你，那么我有一个好消息和一个坏消息。好消息是，模板的类型推导是现代 C++ 最吸引人的特性之一 `auto` 的基础。如果你对 C++98 为模板推导类型的方式感到满意，那么你也会对 C++11 为 `auto` 推导类型的方式感到满意。坏消息是，当模板类型推导规则被应用在 `auto` 的语境中时，它们有时显得不如应用在模板上时那么直观。正因为如此，真正理解模板类型推导中 `auto` 所依赖的那些方面就很重要。本条涵盖了你需要知道的内容。

如果你愿意容忍一点点伪代码，我们可以把函数模板看成这个样子：

```cpp
template<typename T>
void f(ParamType param);
```

一次调用可能长这样：

```cpp
f(expr);                                    // 用某个表达式调用 f
```

在编译期，编译器用 `expr` 推导出两个类型：一个给 `T`，一个给 `ParamType`。这两个类型常常不同，因为 `ParamType` 往往带有修饰，例如 `const` 或引用限定符。举例来说，如果模板这样声明，

```cpp
template<typename T>
void f(const T& param);                     // ParamType 是 const T&
```

而我们有这样的调用，

```cpp
int x = 0;
f(x);                                       // 用一个 int 调用 f
```

`T` 被推导为 `int`，但 `ParamType` 被推导为 `const int&`。

人们自然会期望：为 `T` 推导出的类型，与传给函数的实参类型相同，也就是说，`T` 就是 `expr` 的类型。在上面的例子里确实如此：`x` 是 `int`，`T` 被推导为 `int`。但事情并不总是这样。为 `T` 推导出的类型不仅取决于 `expr` 的类型，还取决于 `ParamType` 的形式。共有三种情况：

- `ParamType` 是指针或引用类型，但不是万能引用（universal reference）。（万能引用在条款 24 中描述。此刻你只需要知道它们存在，并且它们既不同于左值引用，也不同于右值引用。）

- `ParamType` 是万能引用。

- `ParamType` 既不是指针也不是引用。

因此我们有三种类型推导情形要考察。每一种都基于我们关于模板及其调用的一般形式：

```cpp
template<typename T>
void f(ParamType param);

f(expr);                                    // 从 expr 推导 T 和 ParamType
```

## 情况 1：`ParamType` 是引用或指针，但不是万能引用 {#s1}

最简单的情形是 `ParamType` 是引用类型或指针类型，但不是万能引用。在这种情况下，类型推导的工作方式如下：

1. 如果 `expr` 的类型是引用，忽略其中的引用部分。

2. 然后把 `expr` 的类型与 `ParamType` 做模式匹配，以确定 `T`。

例如，如果我们的模板是，

```cpp
template<typename T>
void f(T& param);                           // param 是一个引用
```

并且我们有这些变量声明，

```cpp
int x = 27;                                 // x 是 int
const int cx = x;                           // cx 是 const int
const int& rx = x;                          // rx 是 x 的引用，作为 const int 看待
```

那么在各次调用中，为 `param` 和 `T` 推导出的类型如下：

```cpp
f(x);                                       // T 是 int，param 的类型是 int&
f(cx);                                      // T 是 const int，
                                            // param 的类型是 const int&
f(rx);                                      // T 是 const int，
                                            // param 的类型是 const int&
```

在第二次和第三次调用中，注意：由于 `cx` 和 `rx` 指代的是 `const` 值，`T` 被推导为 `const int`，因而得到的形参类型是 `const int&`。这对调用者很重要。当他们把一个 `const` 对象传给引用形参时，他们期望该对象保持不可修改，也就是说，期望形参是指向 `const` 的引用。这就是为什么把 `const` 对象传给接受 `T&` 形参的模板是安全的：对象的 const 属性于是成为推导出的 `T` 的一部分。

在第三个例子里，注意：尽管 `rx` 的类型是引用，`T` 却被推导为非引用。这是因为在类型推导过程中，`rx` 的引用属性被忽略了。

这些例子展示的都是左值引用形参，但类型推导对右值引用形参的工作方式完全相同。当然，只有右值实参才能传给右值引用形参，但这个限制与类型推导无关。

如果我们把 `f` 的形参类型从 `T&` 改成 `const T&`，情况会有一点变化，但没有任何真正令人意外的地方。`cx` 和 `rx` 的 const 属性继续得到尊重，但由于我们现在假定 `param` 是「指向 const 的引用」，就不再需要把 `const` 推导为 `T` 的一部分：

```cpp
template<typename T>
void f(const T& param);                     // param 现在是指向 const 的引用

int x = 27;                                 // 同前
const int cx = x;                           // 同前
const int& rx = x;                          // 同前

f(x);                                       // T 是 int，param 的类型是 const int&
f(cx);                                      // T 是 int，param 的类型是 const int&
f(rx);                                      // T 是 int，param 的类型是 const int&
```

和之前一样，在类型推导过程中 `rx` 的引用属性被忽略。

如果 `param` 是指针（或指向 const 的指针）而不是引用，情况的工作方式本质上相同：

```cpp
template<typename T>
void f(T* param);                           // param 现在是一个指针

int x = 27;                                 // 同前
const int *px = &x;                         // px 是指向 x 的指针，作为 const int 看待

f(&x);                                      // T 是 int，param 的类型是 int*
f(px);                                      // T 是 const int，
                                            // param 的类型是 const int*
```

读到这里，你也许已经开始打哈欠、打瞌睡了，因为 C++ 的类型推导规则对引用形参和指针形参来说工作得如此自然，把它们落到纸面上实在乏味。一切都显而易见！而这正是一个类型推导系统所应有的表现。

## 情况 2：`ParamType` 是万能引用 {#s2}

对于接受万能引用形参的模板，事情就不那么显而易见了。这类形参的声明方式与右值引用相同（也就是说，在带类型形参 `T` 的函数模板中，万能引用的声明类型是 `T&&`），但当传入左值实参时，它们的行为有所不同。完整的故事在条款 24 中讲述，这里是概要版本：

- 如果 `expr` 是左值，`T` 和 `ParamType` 都被推导为左值引用。这有双重不寻常之处。首先，这是模板类型推导中唯一一种把 `T` 推导为引用的情形。其次，尽管 `ParamType` 是用右值引用的语法声明的，它推导出的类型却是左值引用。

- 如果 `expr` 是右值，则适用「正常」（即情况 1）的规则。

例如：

```cpp
template<typename T>
void f(T&& param);                          // param 现在是万能引用

int x = 27;                                 // 同前
const int cx = x;                           // 同前
const int& rx = x;                          // 同前

f(x);                                       // x 是左值，所以 T 是 int&，
                                            // param 的类型也是 int&
f(cx);                                      // cx 是左值，所以 T 是 const int&，
                                            // param 的类型也是 const int&
f(rx);                                      // rx 是左值，所以 T 是 const int&，
                                            // param 的类型也是 const int&
f(27);                                      // 27 是右值，所以 T 是 int，
                                            // 因此 param 的类型是 int&&
```

条款 24 详细解释了这些例子为什么会有这样的结果。这里的要点是：万能引用形参的类型推导规则，与左值引用形参或右值引用形参的规则不同。特别是，当使用万能引用时，类型推导会区分左值实参与右值实参。而对于非万能引用，这种情况永远不会发生。

## 情况 3：`ParamType` 既不是指针也不是引用 {#s3}

当 `ParamType` 既不是指针也不是引用时，我们处理的是按值传递（pass-by-value）：

```cpp
template<typename T>
void f(T param);                            // param 现在是按值传递
```

这意味着 `param` 将是所传入内容的副本——一个全新的对象。`param` 将是一个新对象这一事实，正是支配如何从 `expr` 推导 `T` 的那些规则的动机：

1. 和之前一样，如果 `expr` 的类型是引用，忽略其中的引用部分。

2. 如果在忽略 `expr` 的引用属性之后，`expr` 是 `const`，也忽略它。如果它是 `volatile`，同样忽略。（`volatile` 对象并不常见，一般只用于实现设备驱动。细节见条款 40。）

因此：

```cpp
int x = 27;                                 // 同前
const int cx = x;                           // 同前
const int& rx = x;                          // 同前

f(x);                                       // T 和 param 的类型都是 int
f(cx);                                      // T 和 param 的类型还是都是 int
f(rx);                                      // T 和 param 的类型仍然都是 int
```

注意，尽管 `cx` 和 `rx` 表示 `const` 值，`param` 却不是 `const`。这很合理。`param` 是一个与 `cx`、`rx` 完全独立的对象——是 `cx` 或 `rx` 的副本。`cx` 和 `rx` 不能被修改，这一点丝毫不能说明 `param` 能不能被修改。这就是为什么在为 `param` 推导类型时忽略 `expr` 的 const 属性（以及可能的 volatile 属性）：仅仅因为 `expr` 不能被修改，并不意味着它的副本也不能被修改。

需要认识到的重要一点是：`const`（以及 `volatile`）只对按值传递的形参被忽略。如我们所见，对于指向 const 的引用形参或指针形参，`expr` 的 const 属性在类型推导中会被保留。但考虑这样一种情况：`expr` 是指向 const 对象的 const 指针，而 `expr` 被传给按值传递的 `param`：

```cpp
template<typename T>
void f(T param);                            // param 仍然是按值传递

const char* const ptr =                     // ptr 是指向 const 对象的 const 指针
  "Fun with pointers";

f(ptr);                                     // 传入类型为 const char * const 的实参
```

这里，星号右侧的 `const` 声明 `ptr` 是 `const`：`ptr` 不能被改为指向别的位置，也不能被置为空。（星号左侧的 `const` 说明 `ptr` 所指的东西——那个字符串——是 `const`，因而不能被修改。）当 `ptr` 传给 `f` 时，构成指针的那些位被复制到 `param` 中。因此，指针本身（`ptr`）是按值传递的。按照按值传递形参的类型推导规则，`ptr` 的 const 属性会被忽略，为 `param` 推导出的类型是 `const char*`，即一个可修改的指针，指向 const 字符串。`ptr` 所指对象的 const 属性在类型推导中被保留，但在复制它来创建新指针 `param` 时，`ptr` 自身的 const 属性被忽略。

## 数组实参 {#s4}

主流的模板类型推导大致就讲完了，但还有一种不太常见的情形值得一提。那就是：数组类型与指针类型不同，尽管它们有时看起来可以互换。造成这种错觉的一个主要原因是，在很多语境下，数组会退化（decay）为指向其首元素的指针。正是这种退化使得下面这样的代码得以编译：

```cpp
const char name[] = "J. P. Briggs";         // name 的类型是
                                            // const char[13]
const char * ptrToName = name;              // 数组退化为指针
```

这里，`const char*` 指针 `ptrToName` 用 `name` 初始化，而 `name` 是 `const char[13]`。这两个类型（`const char*` 和 `const char[13]`）并不相同，但由于数组到指针的退化规则，这段代码可以编译。

但是，如果把一个数组传给接受按值形参的模板，会怎样呢？

```cpp
template<typename T>
void f(T param);                            // 带按值形参的模板

f(name);                                    // T 和 param 被推导为什么类型？
```

我们首先观察到一个事实：函数形参不可能是数组。是的，是的，这样的语法是合法的，

```cpp
void myFunc(int param[]);
```

但数组声明被当作指针声明处理，这意味着 `myFunc` 可以等价地声明成这样：

```cpp
void myFunc(int* param);                    // 与上面是同一个函数
```

数组形参与指针形参的这种等价性，是从 C++ 底部的 C 根基上长出的一片枝叶，它助长了「数组类型与指针类型相同」这一错觉。

由于数组形参声明被当作指针形参处理，按值传给模板函数的数组，其类型被推导为指针类型。这意味着在调用模板 `f` 时，其类型形参 `T` 被推导为 `const char*`：

```cpp
f(name);                                    // name 是数组，但 T 被推导为 const char*
```

但接下来是一个意外。虽然函数不能声明真正的数组形参，但它们可以声明数组的引用形参！所以如果我们把模板 `f` 改成按引用接受实参，

```cpp
template<typename T>
void f(T& param);                           // 带按引用形参的模板
```

并把数组传给它，

```cpp
f(name);                                    // 把数组传给 f
```

为 `T` 推导出的类型就是数组的实际类型！这个类型包含数组的大小，所以在这个例子里，`T` 被推导为 `const char[13]`，而 `f` 的形参类型（对这个数组的引用）是 `const char (&)[13]`。是的，这个语法看起来很可怕，但懂它，能让你在少数关心这类事情的人那里赢得大把分数。

有趣的是，声明数组引用的能力使得可以创建一个推导数组元素个数的模板：

```cpp
// 把数组的大小作为编译期常量返回。（
// 数组形参没有名字，因为我们只关心
// 它包含的元素个数。）
template<typename T, std::size_t N>                 // 关于 constexpr
constexpr std::size_t arraySize(T (&)[N]) noexcept  // 和 noexcept
{                                                   // 的信息
  return N;                                         // 见下
}
```

正如条款 15 所解释的，把这个函数声明为 `constexpr` 使其结果在编译期可用。这样一来就可以声明，比如，一个数组，其元素个数与第二个数组相同，而第二个数组的大小由花括号初始化器计算得出：

```cpp
int keyVals[] = { 1, 3, 7, 9, 11, 22, 35 };  // keyVals 有
                                             // 7 个元素
int mappedVals[arraySize(keyVals)];          // mappedVals 也是
```

当然，作为现代 C++ 开发者，你自然会偏好 `std::array` 而不是内建数组：

```cpp
std::array<int, arraySize(keyVals)> mappedVals;  // mappedVals 的大小是 7
```

至于把 `arraySize` 声明为 `noexcept`，那是为了帮助编译器生成更好的代码。细节见条款 14。

## 函数实参 {#s5}

在 C++ 中能退化为指针的不只是数组。函数类型可以退化为函数指针，而我们讨论过的关于数组类型推导的一切，都适用于函数以及它们到函数指针的退化。于是：

```cpp
void someFunc(int, double);                 // someFunc 是一个函数；
                                            // 类型是 void(int, double)

template<typename T>
void f1(T param);                           // 在 f1 中，param 按值传递

template<typename T>
void f2(T& param);                          // 在 f2 中，param 按引用传递

f1(someFunc);                               // param 被推导为函数指针；
                                            // 类型是 void (*)(int, double)
f2(someFunc);                               // param 被推导为函数引用；
                                            // 类型是 void (&)(int, double)
```

这在实践中很少有什么差别，但如果你打算了解数组到指针的退化，那不妨也了解一下函数到指针的退化。至此，与 `auto` 相关的模板类型推导规则就讲完了。我在开头说过，它们相当直截了当，而且大体上确实如此。然而，在为万能引用推导类型时对左值给予的特殊对待把水搅得有点浑，而数组和函数退化为指针的规则又搅起了更大的浑浊。有时候你简直想抓住编译器，逼它说：「告诉我你到底推导出了什么类型！」当这种情况发生时，翻到条款 4，因为那一整条就是在教你怎么让编译器乖乖照办。

## 要点回顾 {#s6}

!!! tip "要点回顾"
    - 在模板类型推导过程中，引用类型的实参被当作非引用处理，也就是说，它们的引用属性被忽略。
    - 在为万能引用形参推导类型时，左值实参得到特殊对待。
    - 在为按值传递的形参推导类型时，`const` 和/或 `volatile` 实参被当作非 `const`、非 `volatile` 处理。
    - 在模板类型推导过程中，数组或函数名的实参会退化为指针，除非它们被用于初始化引用。
