# 第 5 章　右值引用、移动语义与完美转发 {#emc-ch05}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 5 · Rvalue References, Move Semantics, and Perfect Forwarding</div>

<div class="chap-meta"><span>8 个条款</span><span>约 616 字</span></div>

初次学习时，移动语义（move semantics）和完美转发（perfect forwarding）看起来相当直截了当：

- 移动语义让编译器有可能用开销较小的移动操作取代开销高昂的拷贝操作。正如拷贝构造函数和拷贝赋值运算符让你能控制“拷贝对象”意味着什么，移动构造函数和移动赋值运算符让你能控制“移动”的语义。移动语义还使创建只可移动的类型成为可能，例如 `std::unique_ptr`、`std::future` 和 `std::thread`。

- 完美转发让你能写出接受任意实参、并把它们转发给其他函数的函数模板，且使目标函数收到的实参与传给转发函数的实参完全相同。

右值引用是把这两个相当不同的特性黏合起来的胶水。它们是底层的语言机制，使移动语义和完美转发都成为可能。

你对这些特性的经验越多，就越会意识到最初的印象只是隐喻中冰山的一角。移动语义、完美转发和右值引用的世界比它看上去更微妙。例如，`std::move` 并不移动任何东西，而完美转发并不完美。移动操作并不总比拷贝便宜；即便更便宜，也未必如你所愿那么便宜；而且它们未必总会在“移动有效”的语境中被调用。`type&&` 这个构造并不总是表示右值引用。无论你挖得多深，似乎总有更多东西有待发现。幸运的是，它们的深度是有限的。本章会带你抵达基岩。抵达之后，C++11 的这一部分就会清楚得多。例如，你将了解 `std::move` 和 `std::forward` 的使用惯例；你将能自如面对 `type&&` 的模糊本性；你将理解移动操作的行为特征何以如此多样得令人惊讶。所有这些碎片都会各就各位。到那时，你又会回到起点，因为移动语义、完美转发和右值引用将再次显得相当直截了当。但这一次，它们会一直如此。

在本章的各个条款中，尤其要牢记：形参永远是左值，即使它的类型是右值引用。也就是说，给定

```cpp
void f(Widget&& w);
```

形参 `w` 是左值，尽管它的类型是“指向 `Widget` 的右值引用”。（若对此感到意外，请复习本书开头关于左值和右值的概述。）

<div class="item-list">
<a class="item-link" href="../emc-23/"><span class="item-no">23</span><span class="item-title">理解 std::move 与 std::forward</span><span class="item-en">Understand std::move and std::forward.</span></a>
<a class="item-link" href="../emc-24/"><span class="item-no">24</span><span class="item-title">区分万能引用与右值引用</span><span class="item-en">Distinguish universal references from rvalue references.</span></a>
<a class="item-link" href="../emc-25/"><span class="item-no">25</span><span class="item-title">对右值引用使用 std::move，对万能引用使用 std::forward</span><span class="item-en">Use std::move on rvalue references, std::forward on universal references.</span></a>
<a class="item-link" href="../emc-26/"><span class="item-no">26</span><span class="item-title">避免对万能引用进行重载</span><span class="item-en">Avoid overloading on universal references.</span></a>
<a class="item-link" href="../emc-27/"><span class="item-no">27</span><span class="item-title">熟悉对万能引用重载的替代方案</span><span class="item-en">Familiarize yourself with alternatives to overloading on universal references.</span></a>
<a class="item-link" href="../emc-28/"><span class="item-no">28</span><span class="item-title">理解引用折叠</span><span class="item-en">Understand reference collapsing.</span></a>
<a class="item-link" href="../emc-29/"><span class="item-no">29</span><span class="item-title">假定移动操作不存在、不便宜且未被使用</span><span class="item-en">Assume that move operations are not present, not cheap, and not used.</span></a>
<a class="item-link" href="../emc-30/"><span class="item-no">30</span><span class="item-title">熟悉完美转发的失败情形</span><span class="item-en">Familiarize yourself with perfect forwarding failure cases.</span></a>
</div>
