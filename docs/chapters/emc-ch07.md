# 第 7 章　并发 API {#emc-ch07}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 7 · The Concurrency API</div>

<div class="chap-meta"><span>6 个条款</span><span>约 249 字</span></div>

C++11 的伟大成就之一，是把并发纳入了语言和库。熟悉其他线程 API（例如 pthreads 或 Windows 线程）的程序员，有时会对 C++ 提供的相对精简的特性集感到意外，但那是因为 C++ 对并发的大量支持是以对编译器实现者的约束形式出现的。由此产生的语言保证意味着，在 C++ 历史上第一次，程序员可以写出在所有平台上都具有标准行为的多线程程序。这为构建富于表现力的库奠定了坚实基础，而标准库中的并发元素（任务、future、线程、互斥量、条件变量、原子对象等等）仅仅是开端——这套用于开发并发 C++ 软件的工具，日后必定会日益丰富。

在接下来的条款中请记住，标准库有两个 future 模板：`std::future` 和 `std::shared_future`。在许多情况下，这一区分并不重要，所以我常常就笼统地说 future，指的是这两种。

<div class="item-list">
<a class="item-link" href="../emc-35/"><span class="item-no">35</span><span class="item-title">优先选用基于任务的编程，而非基于线程的编程</span><span class="item-en">Prefer task-based programming to thread-based.</span></a>
<a class="item-link" href="../emc-36/"><span class="item-no">36</span><span class="item-title">若异步执行是必需的，请指定 std::launch::async</span><span class="item-en">Specify std::launch::async if asynchronicity is essential.</span></a>
<a class="item-link" href="../emc-37/"><span class="item-no">37</span><span class="item-title">使 std::thread 在所有路径上不可 join</span><span class="item-en">Make std::threads unjoinable on all paths.</span></a>
<a class="item-link" href="../emc-38/"><span class="item-no">38</span><span class="item-title">注意不同线程句柄的析构行为</span><span class="item-en">Be aware of varying thread handle destructor behavior.</span></a>
<a class="item-link" href="../emc-39/"><span class="item-no">39</span><span class="item-title">考虑用 void future 实现一次性事件通信</span><span class="item-en">Consider void futures for one-shot event communication.</span></a>
<a class="item-link" href="../emc-40/"><span class="item-no">40</span><span class="item-title">对并发使用 std::atomic，对特殊内存使用 volatile</span><span class="item-en">Use std::atomic for concurrency, volatile for special memory.</span></a>
</div>
