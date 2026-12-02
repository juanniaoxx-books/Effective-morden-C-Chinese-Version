# 第 6 章　继承与面向对象设计 {#ec-ch06}

<div class="chap-en">卷一《Effective C++》 · Chapter 6 · Inheritance and Object-Oriented Design</div>

<div class="chap-meta"><span>9 个条款</span><span>约 399 字</span></div>

面向对象编程（object-oriented programming，OOP）风靡了将近二十年，所以你很可能对继承、派生和虚函数这些观念有些经验。就算你只用 C 编过程序，也肯定逃不开 OOP 的那阵喧嚣。

不过，C++ 中的 OOP 大概和你习惯的有些不同。继承可以是单一继承，也可以是多重继承；每一条继承关系可以是 public、protected 或 private，也可以是 virtual 或 nonvirtual。此外还有成员函数方面的选择：virtual？nonvirtual？pure virtual？以及它们与其他语言特性的交互。缺省参数值如何与虚函数互动？继承如何影响 C++ 的名称查找规则？设计上的选择又如何？如果一个类的行为需要可修改，虚函数就是最好的办法吗？

本章把这些都理清楚。此外，我还要解释 C++ 中各种不同特性究竟*意味着*什么——当你使用某个特定构造时，你真正*表达*的是什么。例如，public 继承意味着“is-a”，如果你想让它意味着别的什么，就会遇到麻烦。同样，virtual 函数意味着“接口必须被继承”，而 non-virtual 函数意味着“接口和实现都必须被继承”。未能分辨这些含义，曾让 C++ 程序员吃尽苦头。

如果你理解了 C++ 各种特性的含义，你会发现自己对 OOP 的看法变了。它不再是一门分辨语言特性的功课，而变成确定你想对自己的软件系统说些什么的问题。而一旦你知道自己想说什么，翻译成 C++ 就不那么费劲了。

<div class="item-list">
<a class="item-link" href="../ec-32/"><span class="item-no">32</span><span class="item-title">确定你的 public 继承塑模出 is-a 关系</span><span class="item-en">Make sure public inheritance models “is-a.”</span></a>
<a class="item-link" href="../ec-33/"><span class="item-no">33</span><span class="item-title">避免遮掩继承而来的名称</span><span class="item-en">Avoid hiding inherited names.</span></a>
<a class="item-link" href="../ec-34/"><span class="item-no">34</span><span class="item-title">区分接口继承和实现继承</span><span class="item-en">Differentiate between inheritance of interface and inheritance of implementation.</span></a>
<a class="item-link" href="../ec-35/"><span class="item-no">35</span><span class="item-title">考虑 virtual 函数以外的其他选择</span><span class="item-en">Consider alternatives to virtual functions.</span></a>
<a class="item-link" href="../ec-36/"><span class="item-no">36</span><span class="item-title">绝不重新定义继承而来的 non-virtual 函数</span><span class="item-en">Never redefine an inherited non-virtual function.</span></a>
<a class="item-link" href="../ec-37/"><span class="item-no">37</span><span class="item-title">绝不重新定义继承而来的缺省参数值</span><span class="item-en">Never redefine a function&#x27;s inherited default parameter value.</span></a>
<a class="item-link" href="../ec-38/"><span class="item-no">38</span><span class="item-title">通过复合塑模出 has-a 或“根据某物实现出”</span><span class="item-en">Model “has-a” or “is-implemented-in-terms-of” through composition.</span></a>
<a class="item-link" href="../ec-39/"><span class="item-no">39</span><span class="item-title">明智而审慎地使用 private 继承</span><span class="item-en">Use private inheritance judiciously.</span></a>
<a class="item-link" href="../ec-40/"><span class="item-no">40</span><span class="item-title">明智而审慎地使用多重继承</span><span class="item-en">Use multiple inheritance judiciously.</span></a>
</div>
