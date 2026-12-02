# 第 4 章　设计与声明 {#ec-ch04}

<div class="chap-en">卷一《Effective C++》 · Chapter 4 · Designs and Declarations</div>

<div class="chap-meta"><span>8 个条款</span><span>约 248 字</span></div>

软件设计——即让软件去做你想让它做的事的办法——通常始于相当笼统的想法，但最终会详细到足以支撑具体接口的开发。这些接口随后必须被翻译成 C++ 声明。本章要攻克的就是设计和声明良好 C++ 接口这一问题。我们从大概是所有接口设计中最重要的一条准则开始：接口应当容易被正确使用，而不容易被误用。这为后续一系列更具体的准则铺平了道路，它们涉及正确性、效率、封装、可维护性、可扩展性以及对惯例的遵从等诸多主题。

接下来的内容并不是良好接口设计所需的全部知识，但它点出了其中最重要的若干考量，警示了最常见的若干错误，并为类、函数和模板设计者经常遇到的问题提供了解决办法。

<div class="item-list">
<a class="item-link" href="../ec-18/"><span class="item-no">18</span><span class="item-title">让接口容易被正确使用，不易被误用</span><span class="item-en">Make interfaces easy to use correctly and hard to use incorrectly.</span></a>
<a class="item-link" href="../ec-19/"><span class="item-no">19</span><span class="item-title">设计 class 犹如设计 type</span><span class="item-en">Treat class design as type design.</span></a>
<a class="item-link" href="../ec-20/"><span class="item-no">20</span><span class="item-title">宁以 pass-by-reference-to-const 替换 pass-by-value</span><span class="item-en">Prefer pass-by-reference-to-const to pass-by-value.</span></a>
<a class="item-link" href="../ec-21/"><span class="item-no">21</span><span class="item-title">必须返回对象时，别妄想返回其 reference</span><span class="item-en">Don&#x27;t try to return a reference when you must return an object.</span></a>
<a class="item-link" href="../ec-22/"><span class="item-no">22</span><span class="item-title">将成员变量声明为 private</span><span class="item-en">Declare data members private.</span></a>
<a class="item-link" href="../ec-23/"><span class="item-no">23</span><span class="item-title">宁以 non-member、non-friend 替换 member 函数</span><span class="item-en">Prefer non-member non-friend functions to member functions.</span></a>
<a class="item-link" href="../ec-24/"><span class="item-no">24</span><span class="item-title">若所有参数皆需类型转换，请为此采用 non-member 函数</span><span class="item-en">Declare non-member functions when type conversions should apply to all parameters.</span></a>
<a class="item-link" href="../ec-25/"><span class="item-no">25</span><span class="item-title">考虑写出一个不抛异常的 swap 函数</span><span class="item-en">Consider support for a non-throwing swap.</span></a>
</div>
