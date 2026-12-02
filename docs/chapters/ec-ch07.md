# 第 7 章　模板与泛型编程 {#ec-ch07}

<div class="chap-en">卷一《Effective C++》 · Chapter 7 · Templates and Generic Programming</div>

<div class="chap-meta"><span>8 个条款</span><span>约 290 字</span></div>

C++ 模板最初的动机很直截了当：让创建 `vector`、`list` 和 `map` 这样的类型安全容器成为可能。然而，人们越是使用模板，就发现能用它做的事情种类越多。容器固然好，但泛型编程（generic programming）——写出与所操作对象的类型无关的代码的能力——更好。像 `for_each`、`find` 和 `merge` 这样的 STL 算法就是这类编程的例子。最终人们发现，C++ 的模板机制本身是图灵完备的：它可以用来计算任何可计算的值。这就引出了模板元编程（TMP）：创建在 C++ 编译器内部运行、并在编译完成时停止运行的程序。如今，容器只占 C++ 模板这块馅饼的一小部分。不过，尽管模板的应用如此广泛，所有基于模板的编程背后都有一组核心思想。这些思想正是本章的焦点。

本章不会把你变成模板编程专家，但会让你成为更好的模板程序员。它还会提供你所需的信息，让你想把自己的模板编程边界拓展到多远就拓展到多远。

<div class="item-list">
<a class="item-link" href="../ec-41/"><span class="item-no">41</span><span class="item-title">了解隐式接口和编译期多态</span><span class="item-en">Understand implicit interfaces and compile-time polymorphism.</span></a>
<a class="item-link" href="../ec-42/"><span class="item-no">42</span><span class="item-title">了解 typename 的双重意义</span><span class="item-en">Understand the two meanings of typename.</span></a>
<a class="item-link" href="../ec-43/"><span class="item-no">43</span><span class="item-title">学习处理模板化基类内的名称</span><span class="item-en">Know how to access names in templatized base classes.</span></a>
<a class="item-link" href="../ec-44/"><span class="item-no">44</span><span class="item-title">将与参数无关的代码抽离 templates</span><span class="item-en">Factor parameter-independent code out of templates.</span></a>
<a class="item-link" href="../ec-45/"><span class="item-no">45</span><span class="item-title">运用成员函数模板接受所有兼容类型</span><span class="item-en">Use member function templates to accept “all compatible types.”</span></a>
<a class="item-link" href="../ec-46/"><span class="item-no">46</span><span class="item-title">需要类型转换时请为模板定义非成员函数</span><span class="item-en">Define non-member functions inside templates when type conversions are desired.</span></a>
<a class="item-link" href="../ec-47/"><span class="item-no">47</span><span class="item-title">请使用 traits classes 表现类型信息</span><span class="item-en">Use traits classes for information about types.</span></a>
<a class="item-link" href="../ec-48/"><span class="item-no">48</span><span class="item-title">认识 template 元编程</span><span class="item-en">Be aware of template metaprogramming.</span></a>
</div>
