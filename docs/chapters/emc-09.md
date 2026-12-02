# 条款 9　优先选用别名声明，而非 typedef {#emc-09}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 9</div>
<div class="chap-meta"><span>约 1825 字</span><span>阅读约 4 分钟</span><span>11 个代码块</span></div>

!!! abstract "本条要点"
    别名声明（alias declaration）用 `using` 起头，写起来比 `typedef` 更直观，结构也更贴近类型本身的形状。真正的分水岭在于模板：别名声明可以被模板化，得到别名模板（alias template），而 `typedef` 不能。别名模板还能省去 `::type` 后缀，以及在模板中引用 `typedef` 时常常必需的 `typename` 前缀。

我相信我们都会同意，使用 STL 容器是个好主意；我也希望条款 18 能让你相信，使用 `std::unique_ptr` 是个好主意。但我猜，我们俩谁都不乐意把「`std::unique_ptr<std::unordered_map<std::string, std::string>>`」这样的类型写上一遍以上。光是想想，大概就增加了得腕管综合征的风险。

避免这种医学悲剧其实很容易。引入一个 `typedef`：

```cpp
typedef
    std::unique_ptr<std::unordered_map<std::string, std::string>>
    UPtrMapSS;
```

但 `typedef` 实在是太太太 C++98 了。它们当然在 C++11 里也能用，可 C++11 还提供了别名声明（alias declaration）：

```cpp
using UPtrMapSS =
    std::unique_ptr<std::unordered_map<std::string, std::string>>;
```

既然 `typedef` 和别名声明做的事情完全一样，人们自然要问：是否存在扎实的技术理由，让我们偏好其中一种？

理由是有的，不过在讲它之前，我想先提一句：在处理涉及函数指针的类型时，很多人觉得别名声明更容易接受：

```cpp
// FP 是指向函数的指针的同义词，该函数接受一个 int 和一个
// const std::string&，不返回任何东西
typedef void (*FP)(int, const std::string&);   // typedef
// 与上面含义相同
using FP = void (*)(int, const std::string&);  // 别名声明
```

当然，这两种写法都不怎么好咽，而且反正很少有人花时间处理函数指针类型的同义词，所以这算不上选用别名声明而非 `typedef` 的有力理由。

但有力的理由确实存在：模板。具体来说，别名声明可以被模板化（此时它们被称为别名模板（alias template）），而 `typedef` 不能。这就给 C++11 程序员提供了一种直截了当的机制，用来表达那些在 C++98 中只能靠在模板化的 `struct` 里嵌套 `typedef` 拼凑出来的东西。例如，考虑为使用自定义分配器 `MyAlloc` 的链表定义一个同义词。用别名模板，这不过小菜一碟：

```cpp
template<typename T>                            // MyAllocList<T>
using MyAllocList = std::list<T, MyAlloc<T>>;   // 是 std::list<T,
                                                // MyAlloc<T>> 的同义词
MyAllocList<Widget> lw;                         // 客户端代码
```

用 `typedef`，你就得几乎从零开始把这块蛋糕做出来：

```cpp
template<typename T>                            // MyAllocList<T>::type
struct MyAllocList {                            // 是 std::list<T,
    typedef std::list<T, MyAlloc<T>> type;      // MyAlloc<T>> 的同义词
};
MyAllocList<Widget>::type lw;                   // 客户端代码
```

这还不是最糟的。如果你想在模板内部使用这个 `typedef`，来创建一个持有「由模板形参指定类型」的对象的链表，你还得在 `typedef` 名字前面加上 `typename`：

```cpp
template<typename T>
class Widget {                                  // Widget<T> 含有
private:                                        // 一个 MyAllocList<T>
    typename MyAllocList<T>::type list;         // 作为数据成员
    …
};
```

这里，`MyAllocList<T>::type` 指代的是一个依赖于模板类型形参（`T`）的类型。因此 `MyAllocList<T>::type` 是一个依赖类型（dependent type），而 C++ 众多讨人喜欢的规则之一就是：依赖类型的名字前面必须加 `typename`。

如果 `MyAllocList` 定义为别名模板，那么对 `typename` 的需要就消失了（那个累赘的「`::type`」后缀也一并消失）：

```cpp
template<typename T>
using MyAllocList = std::list<T, MyAlloc<T>>;   // 同前

template<typename T>
class Widget {
private:
    MyAllocList<T> list;                        // 不用 "typename"，
    …                                           // 不用 "::type"
};
```

在你看来，`MyAllocList<T>`（即别名模板的使用）也许和 `MyAllocList<T>::type`（即嵌套 `typedef` 的使用）一样依赖于模板形参 `T`，但你不是编译器。当编译器处理 `Widget` 模板并遇到 `MyAllocList<T>` 的使用时，它们知道 `MyAllocList<T>` 是一个类型的名字，因为 `MyAllocList` 是别名模板：它*必定*命名一个类型。因此 `MyAllocList<T>` 是一个非依赖类型（non-dependent type），`typename` 说明符既不需要也不允许。

另一方面，当编译器在 `Widget` 模板中看到 `MyAllocList<T>::type`（即嵌套 `typedef` 的使用）时，它们无法确知它命名的是一个类型，因为可能存在一个它们尚未见到的 `MyAllocList` 特化，其中 `MyAllocList<T>::type` 指代的是类型之外的东西。这听起来很疯狂，但别因为这个可能性去怪编译器。众所周知，造出这种代码的正是人类。

例如，某位误入歧途的人士可能炮制过这样的东西：

```cpp
class Wine { … };

template<>                          // MyAllocList 在 T 为 Wine
class MyAllocList<Wine> {           // 时的特化
private:
    enum class WineType             // "enum class" 的信息
    { White, Red, Rose };           // 见条款 10
    WineType type;                  // 在这个类里，type 是
    …                               // 一个数据成员！
};
```

如你所见，`MyAllocList<Wine>::type` 并不指代一个类型。如果 `Widget` 以 `Wine` 实例化，那么 `Widget` 模板内的 `MyAllocList<T>::type` 就会指代一个数据成员，而不是类型。于是，在 `Widget` 模板内部，`MyAllocList<T>::type` 是否指代一个类型，老实说取决于 `T` 是什么，这就是编译器坚持要你通过在它前面加 `typename` 来断言它是个类型的原因。

如果你做过任何模板元编程（TMP），那你几乎肯定碰到过「取模板类型形参、由它造出修订后的类型」的需求。例如，给定某个类型 `T`，你可能想去掉 `T` 中包含的 `const` 或引用限定，比如把 `const std::string&` 变成 `std::string`。你也可能想给某个类型加上 `const`，或把它变成左值引用，比如把 `Widget` 变成 `const Widget` 或 `Widget&`。（如果你没做过 TMP，那真可惜，因为要想成为真正高效的 C++ 程序员，你至少得熟悉 C++ 这一方面的基础知识。在条款 23 和条款 27 中，你能看到 TMP 在实际中应用的例子，包括我刚提到的那些类型变换。）C++11 以类型特征（type trait）的形式为你提供了执行这类变换的工具，它们是一批放在头文件 `<type_traits>` 里的模板。那个头文件里有几十种类型特征，其中并非都执行类型变换，但执行变换的那些提供了可预测的接口。给定一个你想施加变换的类型 `T`，得到的类型是 `std::transformation<T>::type`。例如：

```cpp
std::remove_const<T>::type             // 从 const T 得到 T
std::remove_reference<T>::type         // 从 T& 和 T&& 得到 T
std::add_lvalue_reference<T>::type     // 从 T 得到 T&
```

这些注释只是概述这些变换做了什么，别把它们太当真。我明白，在项目里使用之前，你会去查精确的规范。

反正，我在这里的用意不是给你上一堂类型特征教程。我要你注意的是：应用这些变换，意味着每次使用都要在末尾写「`::type`」。如果你在模板内部把它们用于某个类型形参（在实际代码里你几乎总是这样用），那么每次使用前还得再加上 `typename`。这两处语法上的减速带，原因都在于 C++11 的类型特征是以嵌套 `typedef` 的形式实现在模板化 `struct` 里的。没错，它们正是用我一直想说服你相信不如别名模板的那种「类型同义词技术」实现的！

这有其历史原因，但我们略过不谈（我保证，很无聊），因为标准委员会后来才认识到别名模板是更好的做法，并在 C++14 中为所有 C++11 类型变换加入了这样的模板。这些别名有一个共同的形式：每个 C++11 变换 `std::transformation<T>::type`，都有对应的 C++14 别名模板，名为 `std::transformation_t`。例子能让我的意思更清楚：

```cpp
std::remove_const<T>::type             // C++11：const T → T
std::remove_const_t<T>                 // C++14 中对应的写法
std::remove_reference<T>::type         // C++11：T&/T&& → T
std::remove_reference_t<T>             // C++14 中对应的写法
std::add_lvalue_reference<T>::type     // C++11：T → T&
std::add_lvalue_reference_t<T>         // C++14 中对应的写法
```

那些 C++11 的写法在 C++14 中依然有效，但我不知道你为什么会想用它们。即便你没法用上 C++14，自己写这些别名模板也是易如反掌。只需要 C++11 的语言特性，而连小孩都会模仿一种模式，对吧？如果你手头恰好有 C++14 标准的电子版，那就更简单了，只需复制粘贴。来，我帮你开个头：

```cpp
template <class T>
using remove_const_t = typename remove_const<T>::type;
template <class T>
using remove_reference_t = typename remove_reference<T>::type;
template <class T>
using add_lvalue_reference_t =
    typename add_lvalue_reference<T>::type;
```

看到了吧？再简单不过。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - `typedef` 不支持模板化，但别名声明支持。
    - 别名模板避免了「`::type`」后缀，也避免了模板中引用 `typedef` 时常常需要的「`typename`」前缀。
    - C++14 为所有 C++11 类型特征变换都提供了别名模板。
