# slides.addsumtech.com — slide-maker 模板库

[English](README.md) · **简体中文**

在 [slide-maker 中文站](https://slides.addsumtech.com/cn/) 上，你可以逐页播放 PPT，下载 `.pptx` 文件在 PowerPoint 里编辑，也可以沿用喜欢的设计，换上自己的内容。

- 点击[「看作品」](https://slides.addsumtech.com/cn/#languages)，可以浏览 38 套设计。前 30 份 PPT 按作品目录的顺序排列。点击[「更多作品」](https://slides.addsumtech.com/cn/#examples)，可以直接跳到另外 8 份双语作品。它们的封面、播放链接和提示词会随页面语言切换。
- 点击[「看模板」](https://slides.addsumtech.com/cn/?view=templates#languages)，可以对比 30 套模板。每套都有两种配色和九类页面，样张用相同的文字展示不同的排版效果。

要用自己的材料制作 PPT，先按[中文安装指南](https://github.com/addsumtech/slides_maker/blob/main/README_CN.md#快速开始)装好 slide-maker。选好作品或模板后，点击「复制提示词」，把提示词和材料一起发给 AI 助手。

## 维护网站

这个仓库通过 GitHub Pages 发布中英文网站。slide-maker 技能、智能体配置和制作 PPT 的脚本都在[主仓库](https://github.com/addsumtech/slides_maker)。

- [`showcase/catalog.json`](showcase/catalog.json) 列出用已注册模板制作的 30 份 PPT。[`tools/build_showcase.py`](tools/build_showcase.py) 生成封面、页面和播放数据，保留 PowerPoint 原有的动画步骤。
- [`decks.js`](decks.js) 列出另外 8 份双语作品。原始 PPTX 和用于播放的全尺寸页面图都在 [`templates/decks/`](templates/decks/)。
- [`deck.html`](deck.html) 用于播放所有作品。如果原稿有演讲者备注，可以在「讲稿」中查看。带分步动画的页面可以逐次点击播放。旧的 `viewer.html` 链接会自动跳转到对应作品或作品列表。
- [`languages/`](languages/) 中的模板清单和预览素材由主仓库导出。

以下命令都在仓库根目录运行。

- `python3 tools/build_examples.py` 为 8 份双语作品的中英文版本重新生成封面、缩略图和播放数据。脚本直接读取已有的全尺寸页面图，运行前需安装 `PyMuPDF`、`numpy`、`Pillow`、`python-pptx` 和命令行工具 `cwebp`。
- `python3 tools/check_languages_page.py` 用 Chrome 或 Chromium 检查桌面和手机布局。

## 访问统计

只有正式站点会向增和的统计服务发送事件名称。网站遵循浏览器的全局隐私控制（GPC）和「请勿跟踪」（DNT）设置，也会尊重你之前拒绝统计的选择。统计请求不发送页面地址、来源网址、文本或访客 ID，也不使用统计 Cookie。

中英文首页和 `deck.html` 都会加载 `/analytics.js`。切换语言会增加一次浏览量，搜索、打开模板和翻页不会。旧地址 `/languages/` 的跳转页不做统计。`template_copy` 记录成功复制提示词的次数，`deck_download` 记录点击下载 PPTX 的次数。

每个标签页单独记录上次活动的时间。首次浏览或连续 30 分钟没有活动后的下一次浏览，计为一次新访问。如果浏览器禁用了会话存储，网站仍能统计浏览量，但无法估算访问次数。访问次数不代表独立访客人数。
