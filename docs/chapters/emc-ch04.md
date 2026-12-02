# 第 4 章　智能指针 {#emc-ch04}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 4 · Smart Pointers</div>

<div class="chap-meta"><span>5 个条款</span><span>约 949 字</span></div>

诗人和词曲作者对爱情情有独钟。有时也钟情于数数。偶尔两者兼有。伊丽莎白·巴雷特·勃朗宁（“我怎样爱你？让我数数有多少种方式。”）和保罗·西蒙（“离开你的爱人一定有五十种方法。”）对爱与数数各有一套颇不相同的说法，受此启发，我们不妨试着列举原始指针（raw pointer）难以招人喜爱的理由：

1. 它的声明并不能表明它指向的是单个对象还是一个数组。

2. 它的声明丝毫没有透露：用完它所指的东西之后，你是否应当销毁它，也就是说，这个指针是否拥有（own）它所指向的东西。

3. 即使你确定了应当销毁指针所指的东西，也无法得知该怎样销毁。该用 `delete`，还是另有别的销毁机制（例如，应当把指针传给某个专门的销毁函数）？

4. 如果你设法查明该走 `delete` 这条路，理由 1 意味着可能无法确知该用单对象形式（“`delete`”）还是数组形式（“`delete[]`”）。用错形式，结果就是未定义行为。

5. 假设你已确认指针拥有其所指之物并找到了销毁它的办法，也很难保证在代码的每一条路径上（包括因异常而产生的路径）都恰好销毁一次。漏掉一条路径会导致资源泄漏，而销毁超过一次会导致未定义行为。

6. 通常没有办法判断指针是否悬空，即它指向的内存已不再存放该指针本该指向的对象。当对象被销毁而指针仍指向它时，悬空指针（dangling pointer）就出现了。原始指针确实是强大的工具，但几十年的经验表明，只要注意力或纪律稍有松懈，这些工具就会反噬它们表面上的主人。

智能指针（smart pointer）是应对这些问题的一种办法。智能指针是原始指针外面的一层包装，行为与它们所包装的原始指针很像，却避开了其中的许多陷阱。因此，你应当优先选用智能指针而非原始指针。智能指针几乎能做原始指针能做的一切，但出错的机会少得多。

C++11 中有四种智能指针：`std::auto_ptr`、`std::unique_ptr`、`std::shared_ptr` 和 `std::weak_ptr`。它们都旨在帮助管理动态分配的对象的生存期，也就是通过确保这类对象以恰当的方式、在恰当的时机被销毁（包括发生异常时）来避免资源泄漏。

`std::auto_ptr` 是 C++98 遗留下来、已被弃用的产物。它试图把后来成为 C++11 `std::unique_ptr` 的东西标准化。要把这件事做对需要移动语义，而 C++98 没有移动语义。作为变通，`std::auto_ptr` 挪用其拷贝操作来实现移动。这导致了令人意外的代码（拷贝一个 `std::auto_ptr` 会把它置空！）和令人沮丧的使用限制（例如，无法把 `std::auto_ptr` 存进容器）。

`std::unique_ptr` 能做 `std::auto_ptr` 能做的一切，而且做得更多。它同样高效，而且不会扭曲“拷贝一个对象”的含义。它在各方面都优于 `std::auto_ptr`。`std::auto_ptr` 唯一正当的使用场景，是需要用 C++98 编译器编译代码。除非你有这个约束，否则应当用 `std::unique_ptr` 取代 `std::auto_ptr`，并且永不回头。

这些智能指针的 API 差异极大。它们共有的功能大概只有默认构造。由于这些 API 的详尽参考资料随处可见，我会把讨论集中在 API 概览中常常缺失的信息上，例如值得注意的用例、运行时开销分析等。掌握这类信息，可能就决定了你只是用上了这些智能指针，还是有效地用好了它们。

<div class="item-list">
<a class="item-link" href="../emc-18/"><span class="item-no">18</span><span class="item-title">使用 std::unique_ptr 管理独占所有权的资源</span><span class="item-en">Use std::unique_ptr for exclusive-ownership resource management.</span></a>
<a class="item-link" href="../emc-19/"><span class="item-no">19</span><span class="item-title">使用 std::shared_ptr 管理共享所有权的资源</span><span class="item-en">Use std::shared_ptr for shared-ownership resource management.</span></a>
<a class="item-link" href="../emc-20/"><span class="item-no">20</span><span class="item-title">对于类似 std::shared_ptr 且可能悬空的指针，使用 std::weak_ptr</span><span class="item-en">Use std::weak_ptr for std::shared_ptr-like pointers that can dangle.</span></a>
<a class="item-link" href="../emc-21/"><span class="item-no">21</span><span class="item-title">优先选用 std::make_unique 和 std::make_shared，而非直接使用 new</span><span class="item-en">Prefer std::make_unique and std::make_shared to direct use of new.</span></a>
<a class="item-link" href="../emc-22/"><span class="item-no">22</span><span class="item-title">使用 Pimpl 惯用法时，在实现文件中定义特殊成员函数</span><span class="item-en">When using the Pimpl Idiom, define special member functions in the implementation file.</span></a>
</div>
