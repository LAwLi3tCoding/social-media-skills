---
name: xhs-card-design
description: >-
  给小红书笔记做 3:4 配图（含静态 PNG 与动态 WebP 图卡）时用：先规划每张放什么，再挑视觉风格、用 HTML 模板 / guizang /
  xhs-html、HyperFrames、playwright-cli 或 make_motion_webp.py
  渲染，最后跑尺寸与留白检查。也管封面选型和截图处理。
---
# 小红书配图：规划、风格、渲染、检查

配图在第三方核查之后、一次性交用户确认之前做（顺序见 `social-content-router`）。各合集固定用哪种风格见用户的偏好层（如有）。本 skill 的脚本、模板和参考文件都在它自己目录下的 `scripts/`、`templates/`、`references/`。

## 1. 规划（每张放什么）

详见 `references/card-planning.md`。要点：

- 先定主阅读面：概念、原理、科普类把定义、机制、例子、前提写在图卡上，读者只翻图也能懂；新闻、工具类图放截图、对比、关系，正文补版本、权限、额度、条件。
- 封面写对象 + 主张，信息本身当钩子。工具 / Skill 封面要让人一眼看出它是干嘛的，不只写实测数字。排名表、流程图、模块图优先；新闻或引文用原帖截图铺满。
- 长文（小红书「写长文」）封面用和内容相关的照片或图片：演讲者或活动照片、产品界面截图、项目截图；照片上可以叠标题，不用纯文字卡片当封面。竖版 1080×1800（9:15；长文封面按 9:15 显示，3:4 会被裁掉左右两边），同样跑 §5 检查，加 `--size 1080x1800`。卡片图文仍是 3:4。
- 一页推进一步：现象命名 → 对照或机制 → 例子 → 方法或检查；内容少就少做几页。
- 每张最多一个机制图或对比表；表格每格来自原文或实测；自补解释和原文分层（可标「我的理解」）。
- 主卡像一条编辑过的长帖：以文字和高亮引文为主，不为表格而表格。
- 官方原文（prompt、原句）放最后几张作附录。

## 2. 硬规则（所有风格）

- 尺寸 1080×1440（3:4）。所有文字（尤其中文）用 HTML + 字体渲染；生图模型只出插画或背景，图里不许有字。
- 每张排满，不留大块空白：空了就补真实细节、插画或调版式（检查见 §5）。
- 字小、密度高：正文约 25–38px（随模板），标题 56–100px，小字不低于 20px。
- 配图标题直接写信息，不用聊天口吻；中英文断行别挤在一起；标题不以中文句号收尾。
- 每张卡的标题概括这张讲的内容，读者只看标题也知道这张在说什么（写成「谁做了什么、结果怎样」的短句）；不用「发布证明」「社区声明确认」「时间线」这类标签式标题。
- 资讯卡片讲清这件事本身：发生了什么、为什么重要、和读者有什么关系；不排成核查记录或取证清单，来源和时间线放正文或最后一张来源页。
- 模块之间留白收紧：卡片、方框之间的间距不超过正文行高，方框里的内容撑满，不留大块空隙；空了就加真实细节或放大内容，不拉开间距凑满。
- 一页文字过多就拆成两页或删次要信息，不靠缩小字号或继续堆模块（和上一条「空了就加细节」相对，两头都要守住）。子卡片标题用简短短语。对比卡标题写比的是什么或谁领先，不写成「轮次更多、消耗更多」这类代价结论句，除非这张卡本来就在比消耗。
- 文字用稿件原句；为版式加的短标签（VS、STAGE 0N 等）要少，并告诉用户加了哪些。
- 截图放大铺满，裁掉上下白边。
- 不用 emoji 当图标；用 SVG 或同风格插画。插画风格和版面统一，不像拼贴。
- 配色按题材选，干净克制；强调色参考：Claude 陶土橙、OpenAI 绿、DeepSeek 蓝、开源项目 GitHub 深灰或项目品牌色。
- 合集帖：角标写「合集名 · 0N」，页码另放右上角。
- 不用粗糙的 Python / PIL 直接画图。
- 中文字形必须是简体：`@font-face` 不许用 `url(...NotoSansCJK-*.ttc)` / `NotoSerifCJK-*.ttc`（.ttc 默认取第一套日文字形，「门」「说」等会画成日文写法），改用 `src:local("Noto Sans CJK SC")` / `local("Noto Sans CJK SC Bold")`（Serif 同理），并给 `<html lang="zh-CN">`；PIL 读 .ttc 要指定简体那一套的 index。出图后放大看「门」字确认是简体写法。

## 3. 选风格

风格表、配色、字体、模板位置见 `references/styles.md`。挑法：

- 固定合集：选定一种做成模板目录，之后每篇只换内容；用户点名换风格时按用户说的来。
- 轮换合集：每篇可以不同，按内容挑；避开太花哨和太朴素，偏美观克制、有层次（大字标题、强调色块、编号、带阴影图卡，一主一辅两色；手绘和便签只用模板里的 `handdrawn/`、`sticky/`，做不到那个水准就换风格）。
- 开发者新闻、截图类：guizang Swiss 或 `brief_renderer`；模型发布、跑分、价格对比这类数字主导的新闻：杂志大排版（`templates/magazine/`，配色按主题换）；工具 / Skill 介绍：Apple 产品页、报纸、白板手绘。
- 普通读者科普：黑板、黏土、手账、手绘三款、像素。
- 用户没指定：同一页（封面 + 一张内页）出 3–5 种风格样张，拼成对比图让用户挑，再做全套。
- 用户说「模板不行」「太单调 / 古板」时，必须换另一套视觉风格（或出 3–5 种风格样张重选），不能留在原模板里只调留白、圆角或张数；用户说「颜色 ok」只代表配色可沿用，不代表模板通过。

## 4. 渲染

| 方式 | 何时用 | 怎么跑 |
|---|---|---|
| 本包 HTML 模板 | 风格表里的样式 | `scripts/render_html.sh page.html out.png`；Apple 和手绘模板用各自的 `shot.mjs`；像素用 `templates/pixel/render.sh` |
| `templates/magazine/gen.py` | 杂志大排版（新闻、跑分、价格对比） | `python3 templates/magazine/gen.py content.json --out <稿目录>/cards --theme anthropic`（主题有 anthropic / openai / google / crimson，内部调 `scripts/render_html.sh`；页型和 JSON 格式见该目录 README） |
| guizang-social-card（外部包） | Swiss / Editorial、公众号封面、Live Photo | 安装 `npx skills add op7418/guizang-social-card-skill -g -y`；按其 SKILL.md 用 `node scripts/render.mjs`；默认 Swiss + `.poster.xhs`；不改包内模板源文件 |
| xhs-html（外部包，creator-buddy） | 备选排版，62 种风格 | 选偏研究简报 / 瑞士信息图的风格，避开少女可爱风 |
| `templates/brief_renderer/render.py` | 研究简报风备用 | `python3 render.py deck.json --theme brief --density compact` |
| 动态图卡（动画 WebP） | 网页滚动、交互演示、数据/文字动效、前后切换等静态图讲不清的卡片 | 上游用 HyperFrames / `playwright-cli` / 长截图，下游统一用 `scripts/make_motion_webp.py` 转 `.webp` |

外部作图工具不必是小红书专用，能出 3:4 1080×1440 并接进本流程即可。
产物写到 `<稿目录>/cards/`，不写进 skill 目录。换机首次使用先设 `FONTS_DIR` 并跑 `scripts/relocate.sh`。
与本 skill 冲突时：口吻、禁用词、信息密度以 `social-copywriting` 和本 skill 为准，版式可以跟外部包。

### 动态图卡（动画 WebP）规范

小红书网页端（`creator.xiaohongshu.com`）图文上传拒绝 GIF 与 Live 实况图，但接受**动画 WebP（`.webp`）**。1080×1440 的动画 WebP 如果放在封面，在小红书上实际展示是静态的。制作时遵守：

- **位置**：图文笔记的第 1 张（封面）一律用静态 PNG（1080×1440）。动画 WebP 只放在第 2 张及以后，不当封面。
- **格式与尺寸**：输出 `.webp` 动画，3:4 比例，**一律 `720×960`**，关键帧切换、长图滚动、HTML 动效和交互录屏都用这个尺寸。
- **体积上限**：建议控制在 **10MB 以内**（平台硬限 32MB），避免加载慢或被二次压缩。
- **首帧要完整**：动图卡的第一帧本身也要是一张完整、清晰、可读的静态画面（不要黑屏、空白或 `from(x:-700)` 这类让首帧缺元素的入场动画），建议用 `tl.to` 做高亮、变色、位移，并让首帧停留 1000–1500ms。

#### 1) 直接合成（`scripts/make_motion_webp.py`）
- 多帧切换（HTML 渲染的卡片/前后对比）：`python3 scripts/make_motion_webp.py from-frames f1.png f2.png -o cards/03.webp --size 720x960 --duration 1200,900`
- 长图平滑滚动（网页全页截图）：`python3 scripts/make_motion_webp.py from-scroll full.png -o cards/03.webp --size 720x960 --steps 20 --fps 10`
- 视频转动画 WebP（mp4/mov/webm）：`python3 scripts/make_motion_webp.py from-video demo.mp4 -o cards/03.webp --size 720x960 --fps 12 --fit cover`

#### 2) HTML 动效卡（HyperFrames，需已安装 `hyperframes` CLI，可选配套 Skill）
```bash
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
hyperframes init card --example blank --non-interactive --skip-skills
# 改 index.html：手写 720×960（viewport、html/body、data-width/data-height）；
# 中文字体写 @font-face{font-family:"NotoCJK";src:local("Noto Sans CJK SC Bold"),local("Noto Sans CJK SC")}，
# font-family 里只写 "NotoCJK" 避免 check 报 font_family_without_font_face；GSAP 尽量引用本地脚本
cd card && hyperframes check                 # 看 error 是否为 0（末句停留不足 2s 的 warning 可忽略）
hyperframes render -o ../out.mp4 -f 24
python3 scripts/make_motion_webp.py from-video ../out.mp4 -o ../cards/03.webp --size 720x960 --fps 12 --fit cover
```

#### 3) 网页交互录屏（需已安装 `playwright-cli`）
```bash
# playwright-cli 拦 file://，本地页面须先起临时 http 服务
python3 -m http.server 8765 --bind 127.0.0.1 &
playwright-cli open http://127.0.0.1:8765/page.html --browser chrome
playwright-cli resize 720 960
playwright-cli video-start /abs/path/out.webm --size 720x960 --fps 25   # 需要鼠标轨迹可加 --cursor
sleep 1; playwright-cli click "#id"; sleep 1; playwright-cli mousewheel 0 500; sleep 1
playwright-cli video-stop; playwright-cli close; pkill -f "http.server 8765"
python3 scripts/make_motion_webp.py from-video /abs/path/out.webm -o cards/03.webp --size 720x960 --fps 12 --fit cover
```

## 5. 检查（每次出图后）

```bash
python3 scripts/check_cards.py <稿目录>/cards/*.png      # 尺寸 + 空白横带 ≤8% + 8×6 网格留白，须 PASS
python3 ../social-copywriting/scripts/lint_copy.py --text <稿目录>/cards_src/*.html
```

若包含 `.webp` 动态图卡，同样用 `check_cards.py` 检查首帧（`720x960` 时加 `--size 720x960`），并确认 `make_motion_webp.py` 输出 `animated=True` 且文件 ≤10MB。
再逐张看：溢出、重叠、截断、孤字折行、发糊、底部被裁。深色大底（像素风夜空、黑板）或网页滚动首屏网格检查易误报：看图确认那是画面不是空白，再用 `--mode band` 复核并告诉用户。

## 依赖

- Chrome / Chromium（headless 截图）；Python 3 + Pillow + numpy；ffmpeg（视频转动画 WebP）；HyperFrames CLI（Node ≥22.19，可选，HTML 动效卡用）；`playwright-cli`（可选，交互录屏用，复用系统 Chrome + Playwright ffmpeg）；安装位置见用户的偏好层（如有）；Node + playwright（Apple、手绘模板的 `shot.mjs`：`npm i playwright`，或设环境变量 `PLAYWRIGHT_MJS`）。
- 字体（不随包分发，放到 `$FONTS_DIR` 后跑 `scripts/relocate.sh`）：Noto Sans/Serif CJK SC（系统包 `fonts-noto-cjk`）、Inter、JetBrains Mono、得意黑 Smiley Sans（atelier-anchor/smiley-sans）、Fusion Pixel（TakWolf/fusion-pixel-font）、霞鹜文楷 LXGW WenKai（lxgw/LxgwWenKai）、小赖 Xiaolai（lxgw/kose-font）、站酷快乐体（Google Fonts: ZCOOL KuaiLe）、青柯 / 马善政 / 小薇（Google Fonts: ZCOOL QingKe HuangYou、Ma Shan Zheng、ZCOOL XiaoWei）。

用户确认新风格或纠正视觉偏好：风格写进 `references/styles.md`，个人选择写进偏好层。
