# 第 3 章　资源管理 {#ec-ch03}

<div class="chap-en">卷一《Effective C++》 · Chapter 3 · Resource Management</div>

<div class="chap-meta"><span>5 个条款</span><span>约 375 字</span></div>

资源是这样一种东西：你用完之后，需要把它归还给系统。如果不归还，就会出乱子。在 C++ 程序中，最常用的资源是动态分配的内存（如果你分配了内存却从不释放，那就是内存泄漏），但内存只是你必须管理的众多资源之一。其他常见资源包括文件描述符、互斥锁、图形用户界面（GUI）中的字体与画笔、数据库连接以及网络套接字。无论是什么资源，用完之后将其释放都很重要。

在任何条件下，想靠手工来确保这一点都很困难；而一旦把异常、存在多条返回路径的函数，以及那些并未完全理解自己的改动会带来何种影响的维护程序员一并考虑进来，就很清楚：处理资源管理的临时凑合的做法并不够用。

本章先从一种直截了当的、基于对象的资源管理方式讲起，它建立在 C++ 对构造函数、析构函数和拷贝操作的支持之上。经验表明，只要严格遵循这种做法，资源管理问题几乎可以绝迹。随后本章转入专门讨论内存管理的条款。后面这些条款是前面那些更一般性的条款的补充，因为管理内存的对象必须知道怎样才能把这件事做对。

<div class="item-list">
<a class="item-link" href="../ec-13/"><span class="item-no">13</span><span class="item-title">以对象管理资源</span><span class="item-en">Use objects to manage resources.</span></a>
<a class="item-link" href="../ec-14/"><span class="item-no">14</span><span class="item-title">在资源管理类中小心 copying 行为</span><span class="item-en">Think carefully about copying behavior in resource-managing classes.</span></a>
<a class="item-link" href="../ec-15/"><span class="item-no">15</span><span class="item-title">在资源管理类中提供对原始资源的访问</span><span class="item-en">Provide access to raw resources in resource-managing classes.</span></a>
<a class="item-link" href="../ec-16/"><span class="item-no">16</span><span class="item-title">成对使用 new 和 delete 时要采取相同形式</span><span class="item-en">Use the same form in corresponding uses of new and delete.</span></a>
<a class="item-link" href="../ec-17/"><span class="item-no">17</span><span class="item-title">以独立语句将 newed 对象置入智能指针</span><span class="item-en">Store newed objects in smart pointers in standalone statements.</span></a>
</div>
