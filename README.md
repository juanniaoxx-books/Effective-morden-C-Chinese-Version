# Effective C++ 双卷中文译注

Scott Meyers 两本 C++ 经典著作的中文译注站点，使用 MkDocs + Material 构建，可直接发布到 GitHub Pages。

- **卷一《Effective C++（第 3 版）》**（Addison-Wesley，2005）：55 个条款，9 章；
- **卷二《Effective Modern C++》**（O'Reilly，2014）：42 个条款，8 章。

全书共 **97 个条款、17 篇章导语、约 24.7 万字、993 个代码块、267 条术语**。首页采用紧凑的双卷卡片布局，两卷的章目、字数与入口在一屏内可见。

## 目录结构

~~~text
items/                          条款与章导语译文（唯一的内容来源）
  ec-01.md … ec-55.md           卷一 55 个条款
  emc-01.md … emc-42.md         卷二 42 个条款
  ec-ch01.md …                  17 篇章导语
data/items.tsv                  条款登记表（卷、章、中文标题、英文标题、源文件）
data/glossary.tsv               两卷共用术语表
scripts/build_site.py           生成 docs/chapters、目录、术语表、导航与首页统计
scripts/check_translations.py   译文完整性检查
scripts/check_links.py          站内链接与锚点检查
docs/                           MkDocs 源目录
docs/chapters/                  由 items/ 生成的条款页与章导语页
docs/assets/                    CSS、JS、字体、favicon
overrides/                      Material 主题覆写
book.yml                        卷与章的配置
mkdocs.yml                      站点配置（nav 由脚本写入标记区间）
~~~

仓库只保留站点内容与构建脚本：**不包含原书 PDF、PDF 抽取中间文件、构建产物 site/ 与截图**。这些均由 .gitignore 排除或已在整理时删除。

## 本地预览

~~~bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

.venv/bin/python scripts/build_site.py
.venv/bin/mkdocs serve          # http://127.0.0.1:8000/
~~~

只构建静态文件：

~~~bash
.venv/bin/python scripts/build_site.py
.venv/bin/mkdocs build --strict
~~~

构建完成后可打开 site/index.html，或运行 mkdocs serve 预览。

质量检查：

~~~bash
.venv/bin/python scripts/check_translations.py
.venv/bin/python scripts/build_site.py
.venv/bin/mkdocs build --strict
.venv/bin/python scripts/check_links.py
~~~

## 发布到 GitHub Pages

1. 新建仓库并推送 main；
2. 修改 mkdocs.yml 的 site_url 与 extra.repo；
3. 仓库 Settings → Pages → Source 选择 **GitHub Actions**；
4. 推送后 .github/workflows/deploy.yml 会自动构建并发布。

## 体例

- 忠实、完整地翻译正文；代码、标识符与标准库名称保留原文，只翻译注释；
- 原书 Things to Remember 统一为「要点回顾」，用提示块呈现；
- 条款页含「本条要点」摘要、正文、代码与要点回顾；
- 原书交叉引用 Item N 写作「条款 N」，Chapter N 写作「第 N 章」；
- 术语首现「中文（English）」，其后统一中文；全书术语见术语表；
- 收录范围为两书全部 97 个条款与 17 章导语；前言、索引、附录未收录。

## 说明

译文由 AI 辅助翻译，并按统一体例逐条校订；仅供学习交流，原书版权归 Scott Meyers 与 Addison-Wesley / O'Reilly 所有，请勿用于商业用途。仓库不包含原书 PDF。
