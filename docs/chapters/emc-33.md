# 条款 33　对 auto&& 形参使用 decltype 以实施 std::forward {#emc-33}

<div class="chap-en">卷二《Effective Modern C++》 · 第 6 章 Lambda 表达式 · Item 33</div>
<div class="chap-meta"><span>约 1226 字</span><span>阅读约 3 分钟</span><span>9 个代码块</span></div>

!!! abstract "本条要点"
    C++14 的泛型 lambda 里，闭包类的 `operator()` 是个模板，但你无法直接写出它的类型形参 `T`。要让 lambda 完美转发形参，就把形参声明为 `auto&&`，再用 `decltype` 去取它的类型：`std::forward<decltype(param)>(param)`。对左值而言 `decltype` 给出左值引用，符合惯例；对右值而言它给出右值引用，虽不合惯例，折叠之后与惯常写法等价。

C++14 最令人兴奋的特性之一是泛型 lambda（generic lambda）——即在形参说明中使用 `auto` 的 lambda。这个特性的实现很直接：lambda 闭包类中的 `operator()` 是一个模板。例如给定下面这个 lambda，

```cpp
auto f = [](auto x){ return func(normalize(x)); };
```

该闭包类的函数调用运算符看上去像这样：

```cpp
class SomeCompilerGeneratedClassName {
public:
    template<typename T>                    // auto 返回类型的
    auto operator()(T x) const              // 信息见条款 3
    { return func(normalize(x)); }
    …                                       // 闭包类的其他
};                                          // 功能
```

在这个例子中，该 lambda 对它的形参 `x` 所做的唯一一件事，就是把它转发给 `normalize`。如果 `normalize` 对待左值和右值的方式不同，那么这个 lambda 就写得不对，因为它总是把一个左值（形参 `x`）传给 `normalize`，哪怕传给该 lambda 的实参是右值。

写这个 lambda 的正确方式，是让它把 `x` 完美转发给 `normalize`。做到这一点需要对代码做两处改动。首先，`x` 必须变成万能引用（见条款 24）；其次，它必须经由 `std::forward` 传给 `normalize`（见条款 25）。从概念上说，这些都是微不足道的改动：

```cpp
auto f = [](auto&& x)
         { return func(normalize(std::forward<???>(x))); };
```

然而，从概念到实现之间，还存在一个该给 `std::forward` 传什么类型的问题，也就是要确定上面我写着 `???` 的地方该填什么。

通常，当你运用完美转发时，你身处一个带有类型形参 `T` 的模板函数中，所以你只需写 `std::forward<T>`。然而在泛型 lambda 中，你没有可用的类型形参 `T`。在由该 lambda 生成的闭包类里，那个模板化的 `operator()` 中确实有一个 `T`，但无法从 lambda 内部引用它，所以它帮不上你的忙。

条款 28 说明，如果把左值实参传给万能引用形参，该形参的类型会变成左值引用；如果传入的是右值，该形参就变成右值引用。这意味着在我们的 lambda 中，可以通过考察形参 `x` 的类型，来判断传入的实参是左值还是右值。`decltype` 给了我们做到这一点的方法（见条款 3）。如果传入的是左值，`decltype(x)` 产生的将是一个左值引用类型。如果传入的是右值，`decltype(x)` 将产生一个右值引用类型。

条款 28 还说明，调用 `std::forward` 时，惯例规定类型实参应写成左值引用以表示左值，写成非引用类型以表示右值。在我们的 lambda 中，如果 `x` 绑定到左值，`decltype(x)` 将产生左值引用，这符合惯例。然而，如果 `x` 绑定到右值，`decltype(x)` 将产生右值引用，而不是惯常的非引用类型。

但请看看条款 28 中 `std::forward` 的示例 C++14 实现：

```cpp
template<typename T>                                // 位于
T&& forward(remove_reference_t<T>& param)           // 命名空间 std
{
    return static_cast<T&&>(param);
}
```

如果客户端代码想完美转发一个 `Widget` 类型的右值，它通常会以类型 `Widget`（即非引用类型）实例化 `std::forward`，而这个 `std::forward` 模板会产生下面这个函数：

```cpp
Widget&& forward(Widget& param)             // T 为 Widget 时
{                                           // std::forward
    return static_cast<Widget&&>(param);    // 的实例化
}
```

但设想一下，如果客户端代码想完美转发同一个 `Widget` 类型的右值，却不遵循把 `T` 指定为非引用类型的惯例，而是把它指定为右值引用，会发生什么。也就是说，设想 `T` 被指定为 `Widget&&` 会发生什么。在 `std::forward` 完成初次实例化并应用 `std::remove_reference_t` 之后、但在引用折叠之前（再一次，见条款 28），`std::forward` 会像这样：

```cpp
Widget&& && forward(Widget& param)          // T 为 Widget&& 时
{                                           // std::forward 的
    return static_cast<Widget&& &&>(param); // 实例
}                                           // （引用折叠之前）
```

应用「对右值引用的右值引用折叠为单个右值引用」这条引用折叠规则，就得到下面这个实例：

```cpp
Widget&& forward(Widget& param)             // T 为 Widget&& 时
{                                           // std::forward 的
    return static_cast<Widget&&>(param);    // 实例
}                                           // （引用折叠之后）
```

如果你把这个实例与以 `Widget` 调用 `std::forward` 所得到的实例作比较，就会发现它们完全相同。这意味着用一个右值引用类型实例化 `std::forward`，与用一个非引用类型实例化它，得到的结果相同。

这是天大的好消息，因为当右值作为实参传给我们的 lambda 的形参 `x` 时，`decltype(x)` 产生的正是右值引用类型。上面我们已经确认，当左值传给我们的 lambda 时，`decltype(x)` 产生的就是传给 `std::forward` 的惯常类型；而我们现在明白，对于右值，`decltype(x)` 产生的类型虽不合惯例，却仍能得到与惯常类型相同的结果。所以无论左值还是右值，把 `decltype(x)` 传给 `std::forward` 都能得到我们想要的结果。于是我们的完美转发 lambda 可以这样写：

```cpp
auto f =
    [](auto&& param)
    {
        return
            func(normalize(std::forward<decltype(param)>(param)));
    };
```

从这里出发，距离写出一个不仅能接受单个形参、还能接受任意多个形参的完美转发 lambda，只差一跳、一蹦，再加六个点，因为 C++14 的 lambda 也可以是可变参数（variadic）的：

```cpp
auto f =
    [](auto&&... params)
    {
        return
            func(normalize(std::forward<decltype(params)>(params)...));
    };
```

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 对 `auto&&` 形参使用 `decltype`，以便对它们实施 `std::forward`。
