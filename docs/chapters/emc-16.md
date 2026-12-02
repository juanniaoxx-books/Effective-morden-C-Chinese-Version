# 条款 16　让 const 成员函数线程安全 {#emc-16}

<div class="chap-en">卷二《Effective Modern C++》 · 第 3 章 转向现代 C++ · Item 16</div>
<div class="chap-meta"><span>约 1650 字</span><span>阅读约 4 分钟</span><span>8 个代码块</span></div>

!!! abstract "本条要点"
    `const` 成员函数在概念上表示一次读操作，所以多个线程不加同步地调用它，本应是安全的。但如果它像缓存那样暗中修改 `mutable` 成员，就会形成数据竞争（data race），带来未定义行为。解决之道通常是加互斥量；若只需为单个变量或单个内存位置做同步，`std::atomic` 往往更便宜，而一旦有两处或更多状态需要作为一个整体操作，就应当用互斥量。

如果我们在数学领域里工作，可能会觉得有一个表示多项式的类很方便。在这个类里，多半还会有一个计算多项式根（root）的函数，也就是使多项式的值为零的那些值。这样的函数不会修改多项式，所以把它声明为 `const` 是很自然的：

```cpp
class Polynomial {
public:
    using RootsType =               // 保存多项式取值为零
        std::vector<double>;        // 之处的值的数据结构
    …                               // （「using」的信息见条款 9）
    RootsType roots() const;
    …
};
```

计算多项式的根可能很费时，所以不是非算不可，我们就不想算。而如果真的非算不可，我们当然也不希望算不止一次。因此，若不得不计算，我们就缓存多项式的根，并让 `roots` 返回缓存的值。下面是基本做法：

```cpp
class Polynomial {
public:
    using RootsType = std::vector<double>;
    RootsType roots() const
    {
        if (!rootsAreValid) {                    // 若缓存无效
            …                                    // 计算根，
                                                 // 把它们存入 rootVals
            rootsAreValid = true;
        }
        return rootVals;
    }
private:
    mutable bool rootsAreValid{ false };         // 初始化器的信息
    mutable RootsType rootVals{};                // 见条款 7
};
```

从概念上说，`roots` 并不改变它所操作的 `Polynomial` 对象，但作为缓存活动的一部分，它可能需要修改 `rootVals` 和 `rootsAreValid`。这是 `mutable` 的经典用例，也是这些数据成员的声明里带上 `mutable` 的原因。

现在设想两个线程同时对同一个 `Polynomial` 对象调用 `roots`：

```cpp
Polynomial p;
…

/*----- 线程 1 ----- */        /*------- 线程 2 ------- */
auto rootsOfP = p.roots();     auto valsGivingZero = p.roots();
```

这段客户端代码完全合理。`roots` 是 `const` 成员函数，这意味着它表示一次读操作。让多个线程在没有同步的情况下执行读操作是安全的。至少按理说应当安全。但在这个例子里并不安全，因为在 `roots` 内部，这两个线程中的一个或两个可能试图修改数据成员 `rootsAreValid` 和 `rootVals`。这意味着这段代码可能让不同线程在没有同步的情况下读写同一块内存，而这就是数据竞争（data race）的定义。这段代码具有未定义行为。

问题在于 `roots` 被声明为 `const`，却不是线程安全的。这个 `const` 声明在 C++11 中与在 C++98 中一样正确（取多项式的根并不会改变多项式的值），所以需要纠正的是线程安全的缺失。

解决这个问题最简便的办法是常用的那个：用一个互斥量（mutex）：

```cpp
class Polynomial {
public:
    using RootsType = std::vector<double>;
    RootsType roots() const
    {
        std::lock_guard<std::mutex> g(m);   // 锁定互斥量
        if (!rootsAreValid) {               // 若缓存无效
            …                               // 计算并存储根
            rootsAreValid = true;
        }
        return rootVals;
    }                                       // 解锁互斥量
private:
    mutable std::mutex m;
    mutable bool rootsAreValid{ false };
    mutable RootsType rootVals{};
};
```

`std::mutex` 类型的 `m` 被声明为 `mutable`，因为锁定和解锁它是非 `const` 成员函数，而在 `roots`（一个 `const` 成员函数）内部，否则 `m` 就会被当作 `const` 对象。

值得一提的是，由于 `std::mutex` 是只可移动类型（move-only type），也就是可以移动但不能拷贝的类型，向 `Polynomial` 加入 `m` 的一个副作用是：`Polynomial` 失去了被拷贝的能力。不过它仍然可以被移动。

在某些场合，互斥量是杀鸡用牛刀。例如，如果你要做的只是统计某个成员函数被调用了多少次，那么用 `std::atomic` 计数器（即保证其他线程能看到其操作不可分割地发生的计数器，见条款 40）通常是更便宜的做法。（它是否真的更便宜，取决于你运行的硬件以及你的标准库中互斥量的实现。）下面是用 `std::atomic` 统计调用次数的方式：

```cpp
class Point {                                    // 二维点
public:
    …
    double distanceFromOrigin() const noexcept   // 关于 noexcept
    {                                            // 见条款 14
        ++callCount;                             // 原子自增
        return std::sqrt((x * x) + (y * y));
    }
private:
    mutable std::atomic<unsigned> callCount{ 0 };
    double x, y;
};
```

和 `std::mutex` 一样，`std::atomic` 也是只可移动类型，所以 `Point` 中有了 `callCount`，就意味着 `Point` 也是只可移动的。

由于对 `std::atomic` 变量的操作往往比对互斥量的获取和释放更便宜，你可能会忍不住过度依赖 `std::atomic`。例如，在一个缓存「计算代价高昂的 `int`」的类中，你可能会试图用一对 `std::atomic` 变量代替互斥量：

```cpp
class Widget {
public:
    …
    int magicValue() const
    {
        if (cacheValid) return cachedValue;
        else {
            auto val1 = expensiveComputation1();
            auto val2 = expensiveComputation2();
            cachedValue = val1 + val2;   // 呃哦，第 1 部分
            cacheValid = true;           // 呃哦，第 2 部分
            return cachedValue;
        }
    }
private:
    mutable std::atomic<bool> cacheValid{ false };
    mutable std::atomic<int> cachedValue;
};
```

这样能工作，但有时它会比应有的方式费劲得多。考虑：

- 一个线程调用 `Widget::magicValue`，看到 `cacheValid` 为 `false`，执行了两次代价高昂的计算，并把它们的和赋给 `cachedValue`。
- 就在此时，第二个线程调用 `Widget::magicValue`，也看到 `cacheValid` 为 `false`，于是执行了第一个线程刚刚做完的同样两次计算。（这个「第二个线程」实际上可能是好几个线程。）

这种行为与缓存的目标相悖。把赋给 `cachedValue` 和 `cacheValid` 的先后顺序颠倒过来可以消除这个问题，但结果更糟：

```cpp
class Widget {
public:
    …
    int magicValue() const
    {
        if (cacheValid) return cachedValue;
        else {
            auto val1 = expensiveComputation1();
            auto val2 = expensiveComputation2();
            cacheValid = true;                 // 呃哦，第 1 部分
            return cachedValue = val1 + val2;  // 呃哦，第 2 部分
        }
    }
    …
};
```

设想 `cacheValid` 为 `false`，然后：

- 一个线程调用 `Widget::magicValue`，一直执行到把 `cacheValid` 置为 `true` 的那一点。
- 就在那一刻，第二个线程调用 `Widget::magicValue` 并检查 `cacheValid`。看到它为 `true`，该线程就返回 `cachedValue`，哪怕第一个线程还没有对它赋值。于是返回的值是错误的。

这里有个教训。对于需要同步的单个变量或单个内存位置，用 `std::atomic` 就够了；但一旦有两处或更多变量或内存位置需要作为一个整体来操作，你就该用互斥量。对 `Widget::magicValue` 来说，就是下面这样：

```cpp
class Widget {
public:
    …
    int magicValue() const
    {
        std::lock_guard<std::mutex> guard(m);   // 锁定 m
        if (cacheValid) return cachedValue;
        else {
            auto val1 = expensiveComputation1();
            auto val2 = expensiveComputation2();
            cachedValue = val1 + val2;
            cacheValid = true;
            return cachedValue;
        }
    }                                           // 解锁 m
    …
private:
    mutable std::mutex m;
    mutable int cachedValue;                    // 不再是原子类型
    mutable bool cacheValid{ false };           // 不再是原子类型
};
```

那么，本条的前提假设是：多个线程可能同时在一个对象上执行某个 `const` 成员函数。如果你正在写的 `const` 成员函数不存在这种情况——你能保证某个对象上永远不会有不止一个线程执行该成员函数——那么它的线程安全就无关紧要。例如，专为单线程使用而设计的类，其成员函数是否线程安全并不重要。在这类情况下，你可以避开与互斥量和 `std::atomic` 相关的开销，以及它们使含有它们的类变成只可移动类型的副作用。然而，这种不涉及线程的场景越来越少见，而且很可能更加少见。稳妥的判断是：`const` 成员函数会面临并发执行，所以你应该确保你的 `const` 成员函数是线程安全的。

## 要点回顾 {#s1}

!!! tip "要点回顾"
    - 除非你确信某个 `const` 成员函数永远不会在并发语境中使用，否则请让它线程安全。
    - 使用 `std::atomic` 变量可能比互斥量性能更好，但它只适合操作单个变量或单个内存位置。
