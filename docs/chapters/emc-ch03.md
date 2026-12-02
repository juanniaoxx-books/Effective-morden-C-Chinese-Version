# 第 3 章　转向现代 C++ {#emc-ch03}

<div class="chap-en">卷二《Effective Modern C++》 · Chapter 3 · Moving to Modern C++</div>

<div class="chap-meta"><span>11 个条款</span><span>约 169 字</span></div>

说到大牌特性，C++11 和 C++14 有很多可吹嘘之处。`auto`、智能指针、移动语义、lambda 表达式、并发——每一个都如此重要，以致我为它单列一章。掌握这些特性是必须的，但要成为高效的现代 C++ 程序员，还需要一系列较小的步骤。每一步都回答从 C++98 走向现代 C++ 的旅途中冒出来的具体问题。创建对象时，什么时候该用花括号而不是圆括号？为什么别名声明优于 `typedef`？`constexpr` 与 `const` 有何不同？const 成员函数与线程安全之间是什么关系？这个清单还长得很。而本章会逐一给出答案。

<div class="item-list">
<a class="item-link" href="../emc-07/"><span class="item-no">07</span><span class="item-title">创建对象时区分 () 与 {}</span><span class="item-en">Distinguish between () and {} when creating objects.</span></a>
<a class="item-link" href="../emc-08/"><span class="item-no">08</span><span class="item-title">优先选用 nullptr，而非 0 和 NULL</span><span class="item-en">Prefer nullptr to 0 and NULL.</span></a>
<a class="item-link" href="../emc-09/"><span class="item-no">09</span><span class="item-title">优先选用别名声明，而非 typedef</span><span class="item-en">Prefer alias declarations to typedefs.</span></a>
<a class="item-link" href="../emc-10/"><span class="item-no">10</span><span class="item-title">优先选用限定作用域的枚举，而非未限定作用域的枚举</span><span class="item-en">Prefer scoped enums to unscoped enums.</span></a>
<a class="item-link" href="../emc-11/"><span class="item-no">11</span><span class="item-title">优先选用删除函数，而非 private 未定义函数</span><span class="item-en">Prefer deleted functions to private undefined ones.</span></a>
<a class="item-link" href="../emc-12/"><span class="item-no">12</span><span class="item-title">为要覆盖的函数声明 override</span><span class="item-en">Declare overriding functions override.</span></a>
<a class="item-link" href="../emc-13/"><span class="item-no">13</span><span class="item-title">优先选用 const_iterator，而非 iterator</span><span class="item-en">Prefer const_iterators to iterators.</span></a>
<a class="item-link" href="../emc-14/"><span class="item-no">14</span><span class="item-title">若函数不抛异常，就声明为 noexcept</span><span class="item-en">Declare functions noexcept if they won&#x27;t emit exceptions.</span></a>
<a class="item-link" href="../emc-15/"><span class="item-no">15</span><span class="item-title">尽可能使用 constexpr</span><span class="item-en">Use constexpr whenever possible.</span></a>
<a class="item-link" href="../emc-16/"><span class="item-no">16</span><span class="item-title">让 const 成员函数线程安全</span><span class="item-en">Make const member functions thread safe.</span></a>
<a class="item-link" href="../emc-17/"><span class="item-no">17</span><span class="item-title">理解特殊成员函数的生成规则</span><span class="item-en">Understand special member function generation.</span></a>
</div>
