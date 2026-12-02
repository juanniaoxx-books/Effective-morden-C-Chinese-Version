# 第 8 章　微调 {#emc-ch08}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 8 · Tweaks</div>

<div class="chap-meta"><span>2 个条款</span><span>约 172 字</span></div>

对 C++ 中的每一种通用技术或特性来说，总有某些情况适宜使用它，也有某些情况不宜。说明一种通用技术或特性何时使用才合理，通常相当直截了当，但本章涉及两个例外。这里说的通用技术是按值传递（pass-by-value），通用特性是原位构造（emplacement）。何时采用它们，受如此之多的因素影响，我能给出的最好建议就是“考虑”使用它们。尽管如此，两者都是高效现代 C++ 编程中的重要角色，接下来的条款提供了你判断它们是否适合自己的软件所需的信息。

<div class="item-list">
<a class="item-link" href="../emc-41/"><span class="item-no">41</span><span class="item-title">对于可拷贝、移动成本低且总是被拷贝的形参，考虑按值传递</span><span class="item-en">Consider pass by value for copyable parameters that are cheap to move and always copied.</span></a>
<a class="item-link" href="../emc-42/"><span class="item-no">42</span><span class="item-title">考虑使用原位构造而非插入</span><span class="item-en">Consider emplacement instead of insertion.</span></a>
</div>
