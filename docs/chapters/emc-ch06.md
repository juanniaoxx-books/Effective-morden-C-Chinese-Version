# 第 6 章　Lambda 表达式 {#emc-ch06}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 6 · Lambda Expressions</div>

<div class="chap-meta"><span>4 个条款</span><span>约 635 字</span></div>

Lambda 表达式——lambda——是 C++ 编程中的规则改变者。这多少有些出人意料，因为它们并未给这门语言带来任何新的表达力。lambda 能做的每件事，你手工多打点字都能做到。但 lambda 是创建函数对象如此方便的方式，以致它对日常 C++ 软件开发的影响是巨大的。没有 lambda 时，STL 的“`_if`”算法（如 `std::find_if`、`std::remove_if`、`std::count_if` 等）往往只能配上最平凡的谓词来用；而一旦有了 lambda，这些算法配上不平凡条件的使用便蔚然成风。对于可用比较函数定制的算法（如 `std::sort`、`std::nth_element`、`std::lower_bound` 等）也是如此。在 STL 之外，lambda 让人能快速为 `std::unique_ptr` 和 `std::shared_ptr` 创建自定义删除器（见条款 18 和 19），也让线程 API 中条件变量谓词的指定同样直截了当（见条款 39）。在标准库之外，lambda 便于就地指定回调函数、接口适配函数，以及供一次性调用使用的、针对特定上下文的函数。lambda 确实让 C++ 成为一门更令人愉快的编程语言。

与 lambda 相关的词汇可能会让人困惑。这里简要复习一下：

- lambda 表达式就是它字面上的意思：一个表达式。它是源码的一部分。在下面这次调用中，方括号开头的那个表达式就是 lambda：

    ```cpp
    std::find_if(container.begin(), container.end(),
                 [](int val) { return 0 < val && val < 10; });
    ```

- 闭包（closure）是由 lambda 在运行期创建的对象。视捕获模式而定，闭包持有被捕获数据的副本或引用。在上面那次 `std::find_if` 调用中，闭包就是在运行期作为第三个实参传给 `std::find_if` 的那个对象。

- 闭包类（closure class）是实例化出闭包的类。每个 lambda 都会让编译器生成一个独一无二的闭包类。lambda 内部的语句成为其闭包类成员函数中的可执行指令。

lambda 常被用来创建一个只作为某函数实参使用的闭包。上面那次 `std::find_if` 调用就是如此。不过，闭包一般是可以拷贝的，所以通常可能有多个属于同一闭包类型、对应同一个 lambda 的闭包。例如，在下面的代码中，

```cpp
{
  int x;                                 // x 是局部变量
  …
  auto c1 =                              // c1 是该 lambda 产生的
    [x](int y) { return x * y > 55; };   // 闭包的副本
  auto c2 = c1;                          // c2 是 c1 的副本
  auto c3 = c2;                          // c3 是 c2 的副本
  …
}
```

`c1`、`c2` 和 `c3` 都是该 lambda 所产生的闭包的副本。

非正式地说，把 lambda、闭包和闭包类之间的界线模糊掉完全可以接受。但在接下来的条款中，常常需要分清哪些东西存在于编译期（lambda 和闭包类）、哪些存在于运行期（闭包），以及它们彼此如何关联。

<div class="item-list">
<a class="item-link" href="../emc-31/"><span class="item-no">31</span><span class="item-title">避免使用默认捕获模式</span><span class="item-en">Avoid default capture modes.</span></a>
<a class="item-link" href="../emc-32/"><span class="item-no">32</span><span class="item-title">使用初始化捕获将对象移入闭包</span><span class="item-en">Use init capture to move objects into closures.</span></a>
<a class="item-link" href="../emc-33/"><span class="item-no">33</span><span class="item-title">对 auto&amp;&amp; 形参使用 decltype 以实施 std::forward</span><span class="item-en">Use decltype on auto&amp;&amp; parameters to std::forward them.</span></a>
<a class="item-link" href="../emc-34/"><span class="item-no">34</span><span class="item-title">优先选用 lambda，而非 std::bind</span><span class="item-en">Prefer lambdas to std::bind.</span></a>
</div>
