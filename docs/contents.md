---
title: 完整目录
hide:
  - toc
---

# 完整目录

<p class="page-lead">两卷共 97 个条款。按卷、章排列；点击条款进入正文，点击小节跳到对应位置。</p>

<div class="toc-vol">
<h2 id="vol-ec">卷一　Effective C++</h2>
<p class="toc-vol-en">Effective C++: 55 Specific Ways to Improve Your Programs and Designs · 第 3 版 · 55 个条款</p>
<div class="toc-chap"><span class="toc-ch-no">第 1 章</span><a class="toc-ch-title" href="../chapters/ec-ch01/">让自己习惯 C++</a></div>
<a class="toc-ch" href="../chapters/ec-01/"><span class="toc-ch-no">条款 1</span><span class="toc-ch-title">视 C++ 为一个语言联邦</span><span class="toc-ch-en">View C++ as a federation of languages.</span></a>
<a class="toc-ch" href="../chapters/ec-02/"><span class="toc-ch-no">条款 2</span><span class="toc-ch-title">尽量以 const、enum、inline 替换 #define</span><span class="toc-ch-en">Prefer consts, enums, and inlines to #defines.</span></a>
<a class="toc-ch" href="../chapters/ec-03/"><span class="toc-ch-no">条款 3</span><span class="toc-ch-title">尽可能使用 const</span><span class="toc-ch-en">Use const whenever possible.</span></a>
<div class="toc-secs">
<a href="../chapters/ec-03/#s1">const 成员函数</a>
<a href="../chapters/ec-03/#s2">避免 const 和非 const 成员函数中的重复</a>
</div>
<a class="toc-ch" href="../chapters/ec-04/"><span class="toc-ch-no">条款 4</span><span class="toc-ch-title">确定对象被使用前已先被初始化</span><span class="toc-ch-en">Make sure that objects are initialized before they&#x27;re used.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 2 章</span><a class="toc-ch-title" href="../chapters/ec-ch02/">构造、析构与赋值运算</a></div>
<a class="toc-ch" href="../chapters/ec-05/"><span class="toc-ch-no">条款 5</span><span class="toc-ch-title">了解 C++ 默默编写并调用哪些函数</span><span class="toc-ch-en">Know what functions C++ silently writes and calls.</span></a>
<a class="toc-ch" href="../chapters/ec-06/"><span class="toc-ch-no">条款 6</span><span class="toc-ch-title">若不想使用编译器自动生成的函数，就该明确拒绝</span><span class="toc-ch-en">Explicitly disallow the use of compiler-generated functions you do not want.</span></a>
<a class="toc-ch" href="../chapters/ec-07/"><span class="toc-ch-no">条款 7</span><span class="toc-ch-title">为多态基类声明 virtual 析构函数</span><span class="toc-ch-en">Declare destructors virtual in polymorphic base classes.</span></a>
<a class="toc-ch" href="../chapters/ec-08/"><span class="toc-ch-no">条款 8</span><span class="toc-ch-title">别让异常逃离析构函数</span><span class="toc-ch-en">Prevent exceptions from leaving destructors.</span></a>
<a class="toc-ch" href="../chapters/ec-09/"><span class="toc-ch-no">条款 9</span><span class="toc-ch-title">绝不在构造和析构过程中调用 virtual 函数</span><span class="toc-ch-en">Never call virtual functions during construction or destruction.</span></a>
<a class="toc-ch" href="../chapters/ec-10/"><span class="toc-ch-no">条款 10</span><span class="toc-ch-title">令 operator= 返回一个 reference to *this</span><span class="toc-ch-en">Have assignment operators return a reference to *this.</span></a>
<a class="toc-ch" href="../chapters/ec-11/"><span class="toc-ch-no">条款 11</span><span class="toc-ch-title">在 operator= 中处理“自我赋值”</span><span class="toc-ch-en">Handle assignment to self in operator=.</span></a>
<a class="toc-ch" href="../chapters/ec-12/"><span class="toc-ch-no">条款 12</span><span class="toc-ch-title">复制对象时勿忘其每一个成分</span><span class="toc-ch-en">Copy all parts of an object.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 3 章</span><a class="toc-ch-title" href="../chapters/ec-ch03/">资源管理</a></div>
<a class="toc-ch" href="../chapters/ec-13/"><span class="toc-ch-no">条款 13</span><span class="toc-ch-title">以对象管理资源</span><span class="toc-ch-en">Use objects to manage resources.</span></a>
<a class="toc-ch" href="../chapters/ec-14/"><span class="toc-ch-no">条款 14</span><span class="toc-ch-title">在资源管理类中小心 copying 行为</span><span class="toc-ch-en">Think carefully about copying behavior in resource-managing classes.</span></a>
<a class="toc-ch" href="../chapters/ec-15/"><span class="toc-ch-no">条款 15</span><span class="toc-ch-title">在资源管理类中提供对原始资源的访问</span><span class="toc-ch-en">Provide access to raw resources in resource-managing classes.</span></a>
<a class="toc-ch" href="../chapters/ec-16/"><span class="toc-ch-no">条款 16</span><span class="toc-ch-title">成对使用 new 和 delete 时要采取相同形式</span><span class="toc-ch-en">Use the same form in corresponding uses of new and delete.</span></a>
<a class="toc-ch" href="../chapters/ec-17/"><span class="toc-ch-no">条款 17</span><span class="toc-ch-title">以独立语句将 newed 对象置入智能指针</span><span class="toc-ch-en">Store newed objects in smart pointers in standalone statements.</span></a>
<div class="toc-secs">
<a href="../chapters/ec-17/#s1">从一次看似无害的调用说起</a>
<a href="../chapters/ec-17/#s2">求值顺序的缝隙</a>
<a href="../chapters/ec-17/#s3">异常插进来的地方</a>
</div>
<div class="toc-chap"><span class="toc-ch-no">第 4 章</span><a class="toc-ch-title" href="../chapters/ec-ch04/">设计与声明</a></div>
<a class="toc-ch" href="../chapters/ec-18/"><span class="toc-ch-no">条款 18</span><span class="toc-ch-title">让接口容易被正确使用，不易被误用</span><span class="toc-ch-en">Make interfaces easy to use correctly and hard to use incorrectly.</span></a>
<a class="toc-ch" href="../chapters/ec-19/"><span class="toc-ch-no">条款 19</span><span class="toc-ch-title">设计 class 犹如设计 type</span><span class="toc-ch-en">Treat class design as type design.</span></a>
<a class="toc-ch" href="../chapters/ec-20/"><span class="toc-ch-no">条款 20</span><span class="toc-ch-title">宁以 pass-by-reference-to-const 替换 pass-by-value</span><span class="toc-ch-en">Prefer pass-by-reference-to-const to pass-by-value.</span></a>
<a class="toc-ch" href="../chapters/ec-21/"><span class="toc-ch-no">条款 21</span><span class="toc-ch-title">必须返回对象时，别妄想返回其 reference</span><span class="toc-ch-en">Don&#x27;t try to return a reference when you must return an object.</span></a>
<a class="toc-ch" href="../chapters/ec-22/"><span class="toc-ch-no">条款 22</span><span class="toc-ch-title">将成员变量声明为 private</span><span class="toc-ch-en">Declare data members private.</span></a>
<a class="toc-ch" href="../chapters/ec-23/"><span class="toc-ch-no">条款 23</span><span class="toc-ch-title">宁以 non-member、non-friend 替换 member 函数</span><span class="toc-ch-en">Prefer non-member non-friend functions to member functions.</span></a>
<a class="toc-ch" href="../chapters/ec-24/"><span class="toc-ch-no">条款 24</span><span class="toc-ch-title">若所有参数皆需类型转换，请为此采用 non-member 函数</span><span class="toc-ch-en">Declare non-member functions when type conversions should apply to all parameters.</span></a>
<a class="toc-ch" href="../chapters/ec-25/"><span class="toc-ch-no">条款 25</span><span class="toc-ch-title">考虑写出一个不抛异常的 swap 函数</span><span class="toc-ch-en">Consider support for a non-throwing swap.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 5 章</span><a class="toc-ch-title" href="../chapters/ec-ch05/">实现</a></div>
<a class="toc-ch" href="../chapters/ec-26/"><span class="toc-ch-no">条款 26</span><span class="toc-ch-title">尽可能延后变量定义式的出现时间</span><span class="toc-ch-en">Postpone variable definitions as long as possible.</span></a>
<a class="toc-ch" href="../chapters/ec-27/"><span class="toc-ch-no">条款 27</span><span class="toc-ch-title">尽量少做转型动作</span><span class="toc-ch-en">Minimize casting.</span></a>
<a class="toc-ch" href="../chapters/ec-28/"><span class="toc-ch-no">条款 28</span><span class="toc-ch-title">避免返回 handles 指向对象内部成分</span><span class="toc-ch-en">Avoid returning “handles” to object internals.</span></a>
<a class="toc-ch" href="../chapters/ec-29/"><span class="toc-ch-no">条款 29</span><span class="toc-ch-title">为“异常安全”而努力是值得的</span><span class="toc-ch-en">Strive for exception-safe code.</span></a>
<a class="toc-ch" href="../chapters/ec-30/"><span class="toc-ch-no">条款 30</span><span class="toc-ch-title">透彻了解 inlining 的里里外外</span><span class="toc-ch-en">Understand the ins and outs of inlining.</span></a>
<a class="toc-ch" href="../chapters/ec-31/"><span class="toc-ch-no">条款 31</span><span class="toc-ch-title">将文件间的编译依存关系降至最低</span><span class="toc-ch-en">Minimize compilation dependencies between files.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 6 章</span><a class="toc-ch-title" href="../chapters/ec-ch06/">继承与面向对象设计</a></div>
<a class="toc-ch" href="../chapters/ec-32/"><span class="toc-ch-no">条款 32</span><span class="toc-ch-title">确定你的 public 继承塑模出 is-a 关系</span><span class="toc-ch-en">Make sure public inheritance models “is-a.”</span></a>
<a class="toc-ch" href="../chapters/ec-33/"><span class="toc-ch-no">条款 33</span><span class="toc-ch-title">避免遮掩继承而来的名称</span><span class="toc-ch-en">Avoid hiding inherited names.</span></a>
<a class="toc-ch" href="../chapters/ec-34/"><span class="toc-ch-no">条款 34</span><span class="toc-ch-title">区分接口继承和实现继承</span><span class="toc-ch-en">Differentiate between inheritance of interface and inheritance of implementation.</span></a>
<a class="toc-ch" href="../chapters/ec-35/"><span class="toc-ch-no">条款 35</span><span class="toc-ch-title">考虑 virtual 函数以外的其他选择</span><span class="toc-ch-en">Consider alternatives to virtual functions.</span></a>
<div class="toc-secs">
<a href="../chapters/ec-35/#s1">借由 Non-Virtual Interface 惯用法实现 Template Method 模式</a>
<a href="../chapters/ec-35/#s2">借由函数指针实现 Strategy 模式</a>
<a href="../chapters/ec-35/#s3">借由 `tr1::function` 实现 Strategy 模式</a>
<a href="../chapters/ec-35/#s4">“经典”的 Strategy 模式</a>
</div>
<a class="toc-ch" href="../chapters/ec-36/"><span class="toc-ch-no">条款 36</span><span class="toc-ch-title">绝不重新定义继承而来的 non-virtual 函数</span><span class="toc-ch-en">Never redefine an inherited non-virtual function.</span></a>
<a class="toc-ch" href="../chapters/ec-37/"><span class="toc-ch-no">条款 37</span><span class="toc-ch-title">绝不重新定义继承而来的缺省参数值</span><span class="toc-ch-en">Never redefine a function&#x27;s inherited default parameter value.</span></a>
<a class="toc-ch" href="../chapters/ec-38/"><span class="toc-ch-no">条款 38</span><span class="toc-ch-title">通过复合塑模出 has-a 或“根据某物实现出”</span><span class="toc-ch-en">Model “has-a” or “is-implemented-in-terms-of” through composition.</span></a>
<a class="toc-ch" href="../chapters/ec-39/"><span class="toc-ch-no">条款 39</span><span class="toc-ch-title">明智而审慎地使用 private 继承</span><span class="toc-ch-en">Use private inheritance judiciously.</span></a>
<a class="toc-ch" href="../chapters/ec-40/"><span class="toc-ch-no">条款 40</span><span class="toc-ch-title">明智而审慎地使用多重继承</span><span class="toc-ch-en">Use multiple inheritance judiciously.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 7 章</span><a class="toc-ch-title" href="../chapters/ec-ch07/">模板与泛型编程</a></div>
<a class="toc-ch" href="../chapters/ec-41/"><span class="toc-ch-no">条款 41</span><span class="toc-ch-title">了解隐式接口和编译期多态</span><span class="toc-ch-en">Understand implicit interfaces and compile-time polymorphism.</span></a>
<a class="toc-ch" href="../chapters/ec-42/"><span class="toc-ch-no">条款 42</span><span class="toc-ch-title">了解 typename 的双重意义</span><span class="toc-ch-en">Understand the two meanings of typename.</span></a>
<a class="toc-ch" href="../chapters/ec-43/"><span class="toc-ch-no">条款 43</span><span class="toc-ch-title">学习处理模板化基类内的名称</span><span class="toc-ch-en">Know how to access names in templatized base classes.</span></a>
<a class="toc-ch" href="../chapters/ec-44/"><span class="toc-ch-no">条款 44</span><span class="toc-ch-title">将与参数无关的代码抽离 templates</span><span class="toc-ch-en">Factor parameter-independent code out of templates.</span></a>
<a class="toc-ch" href="../chapters/ec-45/"><span class="toc-ch-no">条款 45</span><span class="toc-ch-title">运用成员函数模板接受所有兼容类型</span><span class="toc-ch-en">Use member function templates to accept “all compatible types.”</span></a>
<a class="toc-ch" href="../chapters/ec-46/"><span class="toc-ch-no">条款 46</span><span class="toc-ch-title">需要类型转换时请为模板定义非成员函数</span><span class="toc-ch-en">Define non-member functions inside templates when type conversions are desired.</span></a>
<a class="toc-ch" href="../chapters/ec-47/"><span class="toc-ch-no">条款 47</span><span class="toc-ch-title">请使用 traits classes 表现类型信息</span><span class="toc-ch-en">Use traits classes for information about types.</span></a>
<a class="toc-ch" href="../chapters/ec-48/"><span class="toc-ch-no">条款 48</span><span class="toc-ch-title">认识 template 元编程</span><span class="toc-ch-en">Be aware of template metaprogramming.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 8 章</span><a class="toc-ch-title" href="../chapters/ec-ch08/">定制 new 与 delete</a></div>
<a class="toc-ch" href="../chapters/ec-49/"><span class="toc-ch-no">条款 49</span><span class="toc-ch-title">了解 new-handler 的行为</span><span class="toc-ch-en">Understand the behavior of the new-handler.</span></a>
<a class="toc-ch" href="../chapters/ec-50/"><span class="toc-ch-no">条款 50</span><span class="toc-ch-title">了解 new 和 delete 的合理替换时机</span><span class="toc-ch-en">Understand when it makes sense to replace new and delete.</span></a>
<a class="toc-ch" href="../chapters/ec-51/"><span class="toc-ch-no">条款 51</span><span class="toc-ch-title">编写 new 和 delete 时需固守常规</span><span class="toc-ch-en">Adhere to convention when writing new and delete.</span></a>
<a class="toc-ch" href="../chapters/ec-52/"><span class="toc-ch-no">条款 52</span><span class="toc-ch-title">写了 placement new 也要写 placement delete</span><span class="toc-ch-en">Write placement delete if you write placement new.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 9 章</span><a class="toc-ch-title" href="../chapters/ec-ch09/">杂项</a></div>
<a class="toc-ch" href="../chapters/ec-53/"><span class="toc-ch-no">条款 53</span><span class="toc-ch-title">不要轻忽编译器的警告</span><span class="toc-ch-en">Pay attention to compiler warnings.</span></a>
<a class="toc-ch" href="../chapters/ec-54/"><span class="toc-ch-no">条款 54</span><span class="toc-ch-title">让自己熟悉包括 TR1 在内的标准程序库</span><span class="toc-ch-en">Familiarize yourself with the standard library, including TR1.</span></a>
<a class="toc-ch" href="../chapters/ec-55/"><span class="toc-ch-no">条款 55</span><span class="toc-ch-title">让自己熟悉 Boost</span><span class="toc-ch-en">Familiarize yourself with Boost.</span></a>
</div>
<div class="toc-vol">
<h2 id="vol-emc">卷二　Effective Modern C++</h2>
<p class="toc-vol-en">Effective Modern C++: 42 Specific Ways to Improve Your Use of C++11 and C++14 · 第 1 版 · 42 个条款</p>
<div class="toc-chap"><span class="toc-ch-no">第 1 章</span><a class="toc-ch-title" href="../chapters/emc-ch01/">类型推导</a></div>
<a class="toc-ch" href="../chapters/emc-01/"><span class="toc-ch-no">条款 1</span><span class="toc-ch-title">理解模板类型推导</span><span class="toc-ch-en">Understand template type deduction.</span></a>
<div class="toc-secs">
<a href="../chapters/emc-01/#s1">情况 1：`ParamType` 是引用或指针，但不是万能引用</a>
<a href="../chapters/emc-01/#s2">情况 2：`ParamType` 是万能引用</a>
<a href="../chapters/emc-01/#s3">情况 3：`ParamType` 既不是指针也不是引用</a>
<a href="../chapters/emc-01/#s4">数组实参</a>
<a href="../chapters/emc-01/#s5">函数实参</a>
</div>
<a class="toc-ch" href="../chapters/emc-02/"><span class="toc-ch-no">条款 2</span><span class="toc-ch-title">理解 auto 类型推导</span><span class="toc-ch-en">Understand auto type deduction.</span></a>
<a class="toc-ch" href="../chapters/emc-03/"><span class="toc-ch-no">条款 3</span><span class="toc-ch-title">理解 decltype</span><span class="toc-ch-en">Understand decltype.</span></a>
<a class="toc-ch" href="../chapters/emc-04/"><span class="toc-ch-no">条款 4</span><span class="toc-ch-title">掌握查看推导类型的方法</span><span class="toc-ch-en">Know how to view deduced types.</span></a>
<div class="toc-secs">
<a href="../chapters/emc-04/#s1">IDE 编辑器</a>
<a href="../chapters/emc-04/#s2">运行期输出</a>
</div>
<div class="toc-chap"><span class="toc-ch-no">第 2 章</span><a class="toc-ch-title" href="../chapters/emc-ch02/">auto</a></div>
<a class="toc-ch" href="../chapters/emc-05/"><span class="toc-ch-no">条款 5</span><span class="toc-ch-title">优先选用 auto，而非显式类型声明</span><span class="toc-ch-en">Prefer auto to explicit type declarations.</span></a>
<a class="toc-ch" href="../chapters/emc-06/"><span class="toc-ch-no">条款 6</span><span class="toc-ch-title">当 auto 推导出非预期类型时，使用显式类型初始化的惯用法</span><span class="toc-ch-en">Use the explicitly typed initializer idiom when auto deduces undesired types.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 3 章</span><a class="toc-ch-title" href="../chapters/emc-ch03/">转向现代 C++</a></div>
<a class="toc-ch" href="../chapters/emc-07/"><span class="toc-ch-no">条款 7</span><span class="toc-ch-title">创建对象时区分 () 与 {}</span><span class="toc-ch-en">Distinguish between () and {} when creating objects.</span></a>
<a class="toc-ch" href="../chapters/emc-08/"><span class="toc-ch-no">条款 8</span><span class="toc-ch-title">优先选用 nullptr，而非 0 和 NULL</span><span class="toc-ch-en">Prefer nullptr to 0 and NULL.</span></a>
<a class="toc-ch" href="../chapters/emc-09/"><span class="toc-ch-no">条款 9</span><span class="toc-ch-title">优先选用别名声明，而非 typedef</span><span class="toc-ch-en">Prefer alias declarations to typedefs.</span></a>
<a class="toc-ch" href="../chapters/emc-10/"><span class="toc-ch-no">条款 10</span><span class="toc-ch-title">优先选用限定作用域的枚举，而非未限定作用域的枚举</span><span class="toc-ch-en">Prefer scoped enums to unscoped enums.</span></a>
<a class="toc-ch" href="../chapters/emc-11/"><span class="toc-ch-no">条款 11</span><span class="toc-ch-title">优先选用删除函数，而非 private 未定义函数</span><span class="toc-ch-en">Prefer deleted functions to private undefined ones.</span></a>
<a class="toc-ch" href="../chapters/emc-12/"><span class="toc-ch-no">条款 12</span><span class="toc-ch-title">为要覆盖的函数声明 override</span><span class="toc-ch-en">Declare overriding functions override.</span></a>
<a class="toc-ch" href="../chapters/emc-13/"><span class="toc-ch-no">条款 13</span><span class="toc-ch-title">优先选用 const_iterator，而非 iterator</span><span class="toc-ch-en">Prefer const_iterators to iterators.</span></a>
<a class="toc-ch" href="../chapters/emc-14/"><span class="toc-ch-no">条款 14</span><span class="toc-ch-title">若函数不抛异常，就声明为 noexcept</span><span class="toc-ch-en">Declare functions noexcept if they won&#x27;t emit exceptions.</span></a>
<a class="toc-ch" href="../chapters/emc-15/"><span class="toc-ch-no">条款 15</span><span class="toc-ch-title">尽可能使用 constexpr</span><span class="toc-ch-en">Use constexpr whenever possible.</span></a>
<a class="toc-ch" href="../chapters/emc-16/"><span class="toc-ch-no">条款 16</span><span class="toc-ch-title">让 const 成员函数线程安全</span><span class="toc-ch-en">Make const member functions thread safe.</span></a>
<a class="toc-ch" href="../chapters/emc-17/"><span class="toc-ch-no">条款 17</span><span class="toc-ch-title">理解特殊成员函数的生成规则</span><span class="toc-ch-en">Understand special member function generation.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 4 章</span><a class="toc-ch-title" href="../chapters/emc-ch04/">智能指针</a></div>
<a class="toc-ch" href="../chapters/emc-18/"><span class="toc-ch-no">条款 18</span><span class="toc-ch-title">使用 std::unique_ptr 管理独占所有权的资源</span><span class="toc-ch-en">Use std::unique_ptr for exclusive-ownership resource management.</span></a>
<a class="toc-ch" href="../chapters/emc-19/"><span class="toc-ch-no">条款 19</span><span class="toc-ch-title">使用 std::shared_ptr 管理共享所有权的资源</span><span class="toc-ch-en">Use std::shared_ptr for shared-ownership resource management.</span></a>
<a class="toc-ch" href="../chapters/emc-20/"><span class="toc-ch-no">条款 20</span><span class="toc-ch-title">对于类似 std::shared_ptr 且可能悬空的指针，使用 std::weak_ptr</span><span class="toc-ch-en">Use std::weak_ptr for std::shared_ptr-like pointers that can dangle.</span></a>
<a class="toc-ch" href="../chapters/emc-21/"><span class="toc-ch-no">条款 21</span><span class="toc-ch-title">优先选用 std::make_unique 和 std::make_shared，而非直接使用 new</span><span class="toc-ch-en">Prefer std::make_unique and std::make_shared to direct use of new.</span></a>
<a class="toc-ch" href="../chapters/emc-22/"><span class="toc-ch-no">条款 22</span><span class="toc-ch-title">使用 Pimpl 惯用法时，在实现文件中定义特殊成员函数</span><span class="toc-ch-en">When using the Pimpl Idiom, define special member functions in the implementation file.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 5 章</span><a class="toc-ch-title" href="../chapters/emc-ch05/">右值引用、移动语义与完美转发</a></div>
<a class="toc-ch" href="../chapters/emc-23/"><span class="toc-ch-no">条款 23</span><span class="toc-ch-title">理解 std::move 与 std::forward</span><span class="toc-ch-en">Understand std::move and std::forward.</span></a>
<a class="toc-ch" href="../chapters/emc-24/"><span class="toc-ch-no">条款 24</span><span class="toc-ch-title">区分万能引用与右值引用</span><span class="toc-ch-en">Distinguish universal references from rvalue references.</span></a>
<a class="toc-ch" href="../chapters/emc-25/"><span class="toc-ch-no">条款 25</span><span class="toc-ch-title">对右值引用使用 std::move，对万能引用使用 std::forward</span><span class="toc-ch-en">Use std::move on rvalue references, std::forward on universal references.</span></a>
<a class="toc-ch" href="../chapters/emc-26/"><span class="toc-ch-no">条款 26</span><span class="toc-ch-title">避免对万能引用进行重载</span><span class="toc-ch-en">Avoid overloading on universal references.</span></a>
<a class="toc-ch" href="../chapters/emc-27/"><span class="toc-ch-no">条款 27</span><span class="toc-ch-title">熟悉对万能引用重载的替代方案</span><span class="toc-ch-en">Familiarize yourself with alternatives to overloading on universal references.</span></a>
<div class="toc-secs">
<a href="../chapters/emc-27/#s1">放弃重载</a>
<a href="../chapters/emc-27/#s2">按 `const T&amp;` 传递</a>
<a href="../chapters/emc-27/#s3">按值传递</a>
<a href="../chapters/emc-27/#s4">使用标签分派</a>
<a href="../chapters/emc-27/#s5">约束接受万能引用的模板</a>
<a href="../chapters/emc-27/#s6">取舍</a>
</div>
<a class="toc-ch" href="../chapters/emc-28/"><span class="toc-ch-no">条款 28</span><span class="toc-ch-title">理解引用折叠</span><span class="toc-ch-en">Understand reference collapsing.</span></a>
<a class="toc-ch" href="../chapters/emc-29/"><span class="toc-ch-no">条款 29</span><span class="toc-ch-title">假定移动操作不存在、不便宜且未被使用</span><span class="toc-ch-en">Assume that move operations are not present, not cheap, and not used.</span></a>
<a class="toc-ch" href="../chapters/emc-30/"><span class="toc-ch-no">条款 30</span><span class="toc-ch-title">熟悉完美转发的失败情形</span><span class="toc-ch-en">Familiarize yourself with perfect forwarding failure cases.</span></a>
<div class="toc-secs">
<a href="../chapters/emc-30/#s1">花括号初始化物</a>
<a href="../chapters/emc-30/#s2">以 0 或 NULL 表示的空指针</a>
<a href="../chapters/emc-30/#s3">只有声明没有定义的整体型 static const 数据成员</a>
<a href="../chapters/emc-30/#s4">重载的函数名与模板名</a>
<a href="../chapters/emc-30/#s5">位域</a>
</div>
<div class="toc-chap"><span class="toc-ch-no">第 6 章</span><a class="toc-ch-title" href="../chapters/emc-ch06/">Lambda 表达式</a></div>
<a class="toc-ch" href="../chapters/emc-31/"><span class="toc-ch-no">条款 31</span><span class="toc-ch-title">避免使用默认捕获模式</span><span class="toc-ch-en">Avoid default capture modes.</span></a>
<a class="toc-ch" href="../chapters/emc-32/"><span class="toc-ch-no">条款 32</span><span class="toc-ch-title">使用初始化捕获将对象移入闭包</span><span class="toc-ch-en">Use init capture to move objects into closures.</span></a>
<a class="toc-ch" href="../chapters/emc-33/"><span class="toc-ch-no">条款 33</span><span class="toc-ch-title">对 auto&amp;&amp; 形参使用 decltype 以实施 std::forward</span><span class="toc-ch-en">Use decltype on auto&amp;&amp; parameters to std::forward them.</span></a>
<a class="toc-ch" href="../chapters/emc-34/"><span class="toc-ch-no">条款 34</span><span class="toc-ch-title">优先选用 lambda，而非 std::bind</span><span class="toc-ch-en">Prefer lambdas to std::bind.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 7 章</span><a class="toc-ch-title" href="../chapters/emc-ch07/">并发 API</a></div>
<a class="toc-ch" href="../chapters/emc-35/"><span class="toc-ch-no">条款 35</span><span class="toc-ch-title">优先选用基于任务的编程，而非基于线程的编程</span><span class="toc-ch-en">Prefer task-based programming to thread-based.</span></a>
<a class="toc-ch" href="../chapters/emc-36/"><span class="toc-ch-no">条款 36</span><span class="toc-ch-title">若异步执行是必需的，请指定 std::launch::async</span><span class="toc-ch-en">Specify std::launch::async if asynchronicity is essential.</span></a>
<a class="toc-ch" href="../chapters/emc-37/"><span class="toc-ch-no">条款 37</span><span class="toc-ch-title">使 std::thread 在所有路径上不可 join</span><span class="toc-ch-en">Make std::threads unjoinable on all paths.</span></a>
<a class="toc-ch" href="../chapters/emc-38/"><span class="toc-ch-no">条款 38</span><span class="toc-ch-title">注意不同线程句柄的析构行为</span><span class="toc-ch-en">Be aware of varying thread handle destructor behavior.</span></a>
<a class="toc-ch" href="../chapters/emc-39/"><span class="toc-ch-no">条款 39</span><span class="toc-ch-title">考虑用 void future 实现一次性事件通信</span><span class="toc-ch-en">Consider void futures for one-shot event communication.</span></a>
<a class="toc-ch" href="../chapters/emc-40/"><span class="toc-ch-no">条款 40</span><span class="toc-ch-title">对并发使用 std::atomic，对特殊内存使用 volatile</span><span class="toc-ch-en">Use std::atomic for concurrency, volatile for special memory.</span></a>
<div class="toc-chap"><span class="toc-ch-no">第 8 章</span><a class="toc-ch-title" href="../chapters/emc-ch08/">微调</a></div>
<a class="toc-ch" href="../chapters/emc-41/"><span class="toc-ch-no">条款 41</span><span class="toc-ch-title">对于可拷贝、移动成本低且总是被拷贝的形参，考虑按值传递</span><span class="toc-ch-en">Consider pass by value for copyable parameters that are cheap to move and always copied.</span></a>
<a class="toc-ch" href="../chapters/emc-42/"><span class="toc-ch-no">条款 42</span><span class="toc-ch-title">考虑使用原位构造而非插入</span><span class="toc-ch-en">Consider emplacement instead of insertion.</span></a>
</div>
