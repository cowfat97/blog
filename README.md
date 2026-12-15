# how 的博客

Java、数据库、中间件与大模型开发笔记。

线上阅读：[cowfat97.github.io/blog](https://cowfat97.github.io/blog/)

## 内容入口

- [首页](index.md)：个人介绍、精选笔记与最近维护。
- [笔记库](文章/index.md)：搜索标题、正文和标签，按项目、分类、类型、标签组合筛选。
- [技术标签](标签/index.md)：查看标签及使用次数。
- [专题阅读](专题/index.md)：Java、RAG、Agent、Qwen 与 vLLM 阅读路线。
- [个人思考](文章/Ideas/index.md)：保留在笔记库分类中。
- [关于](about.md)

## 本地预览

```sh
uv venv .venv
uv pip install --python .venv/bin/python -r .mkdocs/requirements.txt
.venv/bin/python -m unittest discover -s .mkdocs/tests -v
.venv/bin/mkdocs serve -f .mkdocs/mkdocs.yml
```

产物验证：`.venv/bin/python .mkdocs/verify_site.py ../site`。

构建：`.venv/bin/mkdocs build -f .mkdocs/mkdocs.yml`，产物位于仓库外的 `../site/`。

## 写作与发布

文章继续放在 `文章/` 的原分类目录，图片放在 `Pic/`。构建时自动补全知识目录并生成浏览器全文索引，不修改源配置。不依赖后端搜索服务。

文章元数据示例

```yaml
---
title: 文章标题
summary: 一两句话说明这篇笔记解决什么问题。
project: Model
category: Inference
type: Experiment
tags:
  - vLLM
  - 性能优化
draft: false
---
```

按文章主要内容选择一个项目、一个分类和一种类型。保留原目录，分类不受目录限制。

| 项目 | 可用分类 |
| --- | --- |
| Model | Inference 推理、Training 训练 |
| Agent | Architecture 架构、Memory 记忆与知识检索、Tool 工具、Planning 规划、Evaluation 评估 |
| Embodied | Perception 感知、Planning 规划、Control 控制、Simulation 仿真 |
| Archive | Java、数据库、中间件、计算机基础、个人思考 |

类型可选 Theory 原理、Tutorial 教程、Experiment 实验、Practice 实践、Reading 阅读、Insight 思考。技术标签填写 2 至 5 个，优先复用已有写法，如 vLLM、Function Calling。标签可跨项目使用。只有已发布笔记中的标签才进入聚合页。

构建时按共同标签数、同项目、同分类的顺序，最多推荐三篇其他有正文的文章。无共同标签时隐藏推荐。笔记库可用 `?project=Model&category=Inference&type=Experiment&tag=vLLM` 组合筛选。

`draft: true` 或 `published: false` 的页面不会进入发布文件、导航与搜索。没有可靠日期的旧笔记不补造发布日期；首页“最近维护”依据 Git 变更顺序生成。

仅发布首页、关于、公众号、文章、专题、标签页及指定图片、CSS、JS 资源。内部说明、脚本、编辑器配置与环境变量不属于发布内容。不要把私人附件放入公开图片目录。

推送 `main` 后，GitHub Actions 运行检查、构建并发布到现有 `gh-pages` 分支；PR 只检查与构建。原来的定时导航同步已移除，旧 `scripts/sync_nav.py` 命令转为构建检查。

实现与验证：[重构说明](.mkdocs/REFACTOR.md)。
