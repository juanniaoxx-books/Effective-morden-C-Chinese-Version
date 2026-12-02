# 第 1 章　类型推导 {#emc-ch01}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 1 · Deducing Types</div>

<div class="chap-meta"><span>4 个条款</span><span>约 353 字</span></div>

C++98 只有一套类型推导（type deduction）规则：用于函数模板的那一套。C++11 对这套规则做了些许修改，又增加了两套：一套用于 `auto`，一套用于 `decltype`。C++14 则进一步扩展了 `auto` 和 `decltype` 可以使用的语境。类型推导日益广泛的应用，把你从逐字写出那些显而易见或冗余的类型的暴政中解放出来。它让 C++ 软件更具适应性，因为在源码某处改动一个类型，会自动通过类型推导传播到其他位置。然而，它也可能让代码更难以推理，因为编译器推导出的类型未必像你希望的那么一目了然。

没有对类型推导运作方式的扎实理解，用现代 C++ 进行高效编程几乎是不可能的。需要进行类型推导的场合实在太多了：调用函数模板时，大多数出现 `auto` 的情形中，`decltype` 表达式里，以及自 C++14 起，使用那个神秘的 `decltype(auto)` 构造的地方。

本章提供每个 C++ 开发者都需要的类型推导知识。它解释模板类型推导如何工作、`auto` 如何在此基础上建立、`decltype` 又如何另辟蹊径。它甚至解释你如何能迫使编译器把其类型推导结果显示出来，从而让你能确保编译器推导的正是你想要的类型。

<div class="item-list">
<a class="item-link" href="../emc-01/"><span class="item-no">01</span><span class="item-title">理解模板类型推导</span><span class="item-en">Understand template type deduction.</span></a>
<a class="item-link" href="../emc-02/"><span class="item-no">02</span><span class="item-title">理解 auto 类型推导</span><span class="item-en">Understand auto type deduction.</span></a>
<a class="item-link" href="../emc-03/"><span class="item-no">03</span><span class="item-title">理解 decltype</span><span class="item-en">Understand decltype.</span></a>
<a class="item-link" href="../emc-04/"><span class="item-no">04</span><span class="item-title">掌握查看推导类型的方法</span><span class="item-en">Know how to view deduced types.</span></a>
</div>
