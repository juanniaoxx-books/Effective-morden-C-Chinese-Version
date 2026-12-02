# 第 2 章　auto {#emc-ch02}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 2 · auto</div>

<div class="chap-meta"><span>2 个条款</span><span>约 154 字</span></div>

从概念上讲，`auto` 简单得不能再简单，但它比看起来要微妙。用它当然省打字，但它还能避免那些困扰手工类型声明的正确性与性能问题。此外，`auto` 推导出的某些类型结果，虽然忠实地遵循了规定的算法，从程序员的角度看却就是错的。遇到这种情况，重要的是知道如何把 `auto` 引向正确答案，因为退回到手工类型声明这条替代路线通常是最好避开的。

这篇简短的一章涵盖 `auto` 的所有里里外外。

<div class="item-list">
<a class="item-link" href="../emc-05/"><span class="item-no">05</span><span class="item-title">优先选用 auto，而非显式类型声明</span><span class="item-en">Prefer auto to explicit type declarations.</span></a>
<a class="item-link" href="../emc-06/"><span class="item-no">06</span><span class="item-title">当 auto 推导出非预期类型时，使用显式类型初始化的惯用法</span><span class="item-en">Use the explicitly typed initializer idiom when auto deduces undesired types.</span></a>
</div>
