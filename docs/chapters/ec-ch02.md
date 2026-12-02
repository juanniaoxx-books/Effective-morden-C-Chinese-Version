# 第 2 章　构造、析构与赋值运算 {#ec-ch02}

<div class="chap-en">卷一《Effective C++》 · Chapter 2 · Constructors, Destructors, and Assignment Operators</div>

<div class="chap-meta"><span>8 个条款</span><span>约 165 字</span></div>

你写的几乎每个类都会有一个或多个构造函数、一个析构函数和一个拷贝赋值运算符。这毫不奇怪。它们是家常必备的函数，掌控着一些基本操作：让一个新对象诞生并确保它被初始化，销毁一个对象并确保它被妥善清理，以及给一个对象赋予新的值。在这些函数上犯错，会给你所有的类带来深远而令人不快的后果，所以把它们写对至关重要。本章就如何组合这些构成良构类（well-formed class）之骨架的函数给出指导。

<div class="item-list">
<a class="item-link" href="../ec-05/"><span class="item-no">05</span><span class="item-title">了解 C++ 默默编写并调用哪些函数</span><span class="item-en">Know what functions C++ silently writes and calls.</span></a>
<a class="item-link" href="../ec-06/"><span class="item-no">06</span><span class="item-title">若不想使用编译器自动生成的函数，就该明确拒绝</span><span class="item-en">Explicitly disallow the use of compiler-generated functions you do not want.</span></a>
<a class="item-link" href="../ec-07/"><span class="item-no">07</span><span class="item-title">为多态基类声明 virtual 析构函数</span><span class="item-en">Declare destructors virtual in polymorphic base classes.</span></a>
<a class="item-link" href="../ec-08/"><span class="item-no">08</span><span class="item-title">别让异常逃离析构函数</span><span class="item-en">Prevent exceptions from leaving destructors.</span></a>
<a class="item-link" href="../ec-09/"><span class="item-no">09</span><span class="item-title">绝不在构造和析构过程中调用 virtual 函数</span><span class="item-en">Never call virtual functions during construction or destruction.</span></a>
<a class="item-link" href="../ec-10/"><span class="item-no">10</span><span class="item-title">令 operator= 返回一个 reference to *this</span><span class="item-en">Have assignment operators return a reference to *this.</span></a>
<a class="item-link" href="../ec-11/"><span class="item-no">11</span><span class="item-title">在 operator= 中处理“自我赋值”</span><span class="item-en">Handle assignment to self in operator=.</span></a>
<a class="item-link" href="../ec-12/"><span class="item-no">12</span><span class="item-title">复制对象时勿忘其每一个成分</span><span class="item-en">Copy all parts of an object.</span></a>
</div>
