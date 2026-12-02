# 第 5 章　实现 {#ec-ch05}

<div class="chap-en">卷一《Effective C++》 · Chapter 5 · Implementations</div>

<div class="chap-meta"><span>6 个条款</span><span>约 217 字</span></div>

在大多数情况下，为你的类（以及类模板）想出恰当的定义、为你的函数（以及函数模板）想出恰当的声明，就已经打赢了大半场仗。一旦这些做对了，相应的实现基本上都直截了当。尽管如此，仍有一些事情需要提防。过早定义变量会拖累性能。滥用类型转换会导致代码缓慢、难以维护，还会染上隐蔽的 bug。返回指向对象内部的句柄（handle）会破坏封装，并让客户拿到悬空的句柄。不考虑异常的影响会导致资源泄漏和数据结构损坏。过度内联会造成代码膨胀。过度耦合会造成长得无法接受的构建时间。

所有这些问题都可以避免。本章说明如何避免。

<div class="item-list">
<a class="item-link" href="../ec-26/"><span class="item-no">26</span><span class="item-title">尽可能延后变量定义式的出现时间</span><span class="item-en">Postpone variable definitions as long as possible.</span></a>
<a class="item-link" href="../ec-27/"><span class="item-no">27</span><span class="item-title">尽量少做转型动作</span><span class="item-en">Minimize casting.</span></a>
<a class="item-link" href="../ec-28/"><span class="item-no">28</span><span class="item-title">避免返回 handles 指向对象内部成分</span><span class="item-en">Avoid returning “handles” to object internals.</span></a>
<a class="item-link" href="../ec-29/"><span class="item-no">29</span><span class="item-title">为“异常安全”而努力是值得的</span><span class="item-en">Strive for exception-safe code.</span></a>
<a class="item-link" href="../ec-30/"><span class="item-no">30</span><span class="item-title">透彻了解 inlining 的里里外外</span><span class="item-en">Understand the ins and outs of inlining.</span></a>
<a class="item-link" href="../ec-31/"><span class="item-no">31</span><span class="item-title">将文件间的编译依存关系降至最低</span><span class="item-en">Minimize compilation dependencies between files.</span></a>
</div>
