# 第 8 章　定制 new 与 delete {#ec-ch08}

<div class="chap-en">卷一《Effective C++》 · Chapter 8 · Customizing new and delete</div>

<div class="chap-meta"><span>4 个条款</span><span>约 538 字</span></div>

在如今这个许多计算环境都号称内建垃圾回收支持（例如 Java 和 .NET）的时代，C++ 手工管理内存的做法看起来相当老派。然而，许多开发要求苛刻的系统级应用的开发者选择 C++，*正是因为*它能让人手工管理内存。这些开发者研究自己软件的内存使用特征，并量身定制分配与释放例程，为他们所构建的系统提供尽可能好的性能（无论时间上还是空间上）。

要做到这一点，需要理解 C++ 的内存管理例程如何行事，这正是本章的焦点。这场游戏中的两个主要角色是分配与释放例程（`operator new` 和 `operator delete`），而 new-handler（new 处理函数）扮演配角——当 `operator new` 无法满足内存请求时，被调用的就是它。

多线程环境下的内存管理会带来单线程系统中不存在的挑战，因为堆和 new-handler 都是可修改的全局资源，会受制于那些困扰多线程系统的竞态条件。本章的许多条款都会提到可修改的静态数据的使用，这向来是让有线程意识的程序员高度警惕的东西。如果没有恰当的同步、没有使用无锁算法，或者没有经过精心设计来防止并发访问，对内存例程的调用就可能导致令人莫名其妙的行为，或者破坏堆管理数据结构。与其反复提醒你这个危险，我不如在这里说一次，并假定你在本章余下部分都记着它。

另一件要记在心里的事是：`operator new` 和 `operator delete` 只适用于单个对象的分配。数组的内存由 `operator new[]` 分配、由 `operator delete[]` 释放。（两种情况都请注意函数名里的“`[]`”部分。）除非另有说明，我关于 `operator new` 和 `operator delete` 所写的一切也同样适用于 `operator new[]` 和 `operator delete[]`。

最后请注意，STL 容器的堆内存是由容器自己的分配器对象管理的，而不是直接由 `new` 和 `delete` 管理。既然如此，本章对 STL 分配器就无可置评。

<div class="item-list">
<a class="item-link" href="../ec-49/"><span class="item-no">49</span><span class="item-title">了解 new-handler 的行为</span><span class="item-en">Understand the behavior of the new-handler.</span></a>
<a class="item-link" href="../ec-50/"><span class="item-no">50</span><span class="item-title">了解 new 和 delete 的合理替换时机</span><span class="item-en">Understand when it makes sense to replace new and delete.</span></a>
<a class="item-link" href="../ec-51/"><span class="item-no">51</span><span class="item-title">编写 new 和 delete 时需固守常规</span><span class="item-en">Adhere to convention when writing new and delete.</span></a>
<a class="item-link" href="../ec-52/"><span class="item-no">52</span><span class="item-title">写了 placement new 也要写 placement delete</span><span class="item-en">Write placement delete if you write placement new.</span></a>
</div>
