<p align="center">
  <a href="https://slides.addsumtech.com/cn/#languages"><img src="docs/readme/banner-zh.webp" alt="slide-maker 模板库，点击浏览全部 38 套 PPT 模板" width="100%"></a>
</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a> · <strong>简体中文</strong>
</p>

[slide-maker 模板库](https://slides.addsumtech.com/cn/#languages) 收录了 38 套 PPT 模板。每套都能在线逐页播放，也可以下载 `.pptx` 文件，在 PowerPoint 里编辑。

看中哪一套，就点「复制提示词」，把提示词和自己的材料一起发给已安装 [slide-maker](https://github.com/addsumtech/slides_maker/blob/main/README_CN.md#快速开始) 的 AI 助手。想先比较配色和版式，也可以[浏览样张](https://slides.addsumtech.com/cn/?view=templates#languages)。

## 维护网站

本仓库通过 GitHub Pages 发布[中英文网站](https://slides.addsumtech.com/cn/)。slide-maker 技能、智能体配置和制作 PPT 的脚本都在[主仓库](https://github.com/addsumtech/slides_maker)。

- [`tools/build_showcase.py`](tools/build_showcase.py) 为 [`showcase/catalog.json`](showcase/catalog.json) 中的 PPT 生成封面、页面和动画数据。
- [`decks.js`](decks.js) 中列出的双语 PPT 使用 [`templates/decks/`](templates/decks/) 下的中英文原稿和全尺寸页面图。
- [`deck.html`](deck.html) 用于播放所有作品。如果原稿有演讲者备注，可以在「讲稿」中查看。带分步动画的页面可以逐次点击播放。旧的 `viewer.html` 链接会自动跳转到对应作品或作品列表。
- [`languages/`](languages/) 中的模板清单和预览素材由主仓库导出。样张展示了两种配色和九类页面。

以下命令都在仓库根目录运行。

- `python3 tools/build_examples.py` 读取已有的全尺寸页面图，重新生成 `decks.js` 中双语 PPT 的封面、缩略图和播放数据。运行前需安装 `PyMuPDF`、`numpy`、`Pillow`、`python-pptx` 和命令行工具 `cwebp`。
- `python3 tools/check_languages_page.py` 用 Chrome 或 Chromium 检查桌面和手机布局。

## 访问统计

只有正式站点会向增和的统计服务发送事件名称。网站遵循浏览器的全局隐私控制（GPC）和「请勿跟踪」（DNT）设置，也会尊重你之前拒绝统计的选择。统计请求不发送页面地址、来源网址、文本或访客 ID，也不使用统计 Cookie。

中英文首页和 `deck.html` 都会加载 `/analytics.js`。切换语言会增加一次浏览量，搜索、打开模板和翻页不会。旧地址 `/languages/` 的跳转页不做统计。`template_copy` 记录成功复制提示词的次数，`deck_download` 记录点击下载 PPTX 的次数。

每个标签页单独记录上次活动的时间。首次浏览或连续 30 分钟没有活动后的下一次浏览，计为一次新访问。如果浏览器禁用了会话存储，网站仍能统计浏览量，但无法估算访问次数。访问次数不代表独立访客人数。
