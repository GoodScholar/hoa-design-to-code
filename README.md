# Design to Code Skill

Design to Code 是一个面向 Codex / Claude 的设计稿转代码 skill。

它不是 UI 生图 skill。它主要面向已有 UI 截图、Figma 导出图、设计稿图片或浏览器截图，将视觉参考还原为：

- standalone HTML/CSS 页面；或
- 当前 UI 项目中的页面、路由、组件、screen 或 preview。

它适合用在这类场景：

- 给 AI 一张 UI 截图，让它还原成 HTML/CSS。
- 把 landing page 设计稿做成静态网页。
- 把 SaaS 页面、后台页面、空状态页面还原成前端页面。
- 在 React、Next.js、Vue、Nuxt、Svelte、Astro、Angular、Vite、Flutter、React Native、Taro、uni-app 等 UI 项目中，根据设计稿生成项目代码。
- 避免 AI 直接照图写代码后，把页面挤变形、资产画糊、比例跑偏，或绕开项目已有框架和样式规范。

## 这个 skill 解决什么问题？

很多人会直接对 AI 说：

```text
根据这张图生成前端代码
```

但这样容易翻车。

因为 AI 被迫同时做多件事：

- 理解页面结构。
- 复刻视觉样式。
- 判断哪些复杂视觉元素应该作为资产。
- 判断当前项目使用什么前端框架。
- 判断应该生成页面、路由、组件还是静态 HTML。
- 临时处理截图验证和视觉误差。

这个 skill 会让 AI 先把任务拆开：

- 哪些部分应该用代码渲染。
- 哪些部分应该当作图片资产。
- 页面应该按什么画布比例展示。
- 当前目录是否是可识别的 UI 项目。
- 如果是前端项目，应该沿用什么框架、目录、样式体系和组件库。
- 如果不是可识别的 UI 项目，是否回退为 standalone preview。
- 写完后应该如何验证和修正视觉误差。

核心流程是：

1. 先拆解页面地图。
2. 分离代码结构和视觉资产。
3. 自动识别 UI 项目、框架和样式体系。
4. 选择输出路径：项目原生代码或 standalone preview。
5. 设置设计稿画布和浏览器展示比例。
6. 写代码。
7. 浏览器截图或项目原生命令验证。
8. 对比修正视觉误差。

## 默认行为

Design to Code 使用双轨流程：

### 当前目录是 UI 项目

默认优先生成项目内代码。

它会尝试识别：

- React / Vite React
- Next.js
- Vue / Vite Vue
- Nuxt
- Svelte / SvelteKit
- Astro
- Angular
- Flutter
- React Native / Expo
- Taro / uni-app / 小程序
- Tailwind、CSS Modules、SCSS、styled-components、emotion 等样式体系
- shadcn/ui、MUI、Ant Design、Chakra UI、Radix UI、Headless UI 或项目自定义组件库

识别成功后，skill 会优先沿用项目现有结构，而不是另起一个无关 HTML 文件。

### 当前目录不是可识别 UI 项目

默认回退到 standalone preview；如果用户已明确指定框架，则按该框架实现。

这种模式保留原来的视觉还原流程：

```text
拆解 → 分离资产 → 设置画布 → 写 HTML/CSS → 截图 → 对比 → 修正
```

### 识别不确定时

如果出现多框架信号冲突、monorepo 目标不清楚、样式体系冲突、输出路径不明确，skill 应该先询问，不盲目写入。

不限制技术栈。识别到 Flutter、React Native、uni-app、Taro、小程序或其他 UI 框架时，优先遵循目标项目的原生目录、组件、导航、资源、可访问性和验证约定。

## 安装方法

### Codex

在本仓库根目录执行：

```bash
mkdir -p ~/.codex/skills/design-to-code
cp SKILL.md README.md LICENSE ~/.codex/skills/design-to-code/
cp -R agents references scripts ~/.codex/skills/design-to-code/
```

### Claude

在本仓库根目录执行：

```bash
mkdir -p ~/.claude/skills/design-to-code
cp SKILL.md README.md LICENSE ~/.claude/skills/design-to-code/
cp -R agents references scripts ~/.claude/skills/design-to-code/
```

安装后确认目标目录下直接存在 `SKILL.md`，不要再套一层 `design-to-code/`。

## 使用方法

在 Codex 或 Claude 里，可以这样说：

```text
Use $design-to-code to recreate this UI design as code.
```

也可以直接用中文：

```text
使用 design-to-code，把这张设计稿还原成当前项目的前端代码。
```

如果只想要静态页面，可以明确说明：

```text
使用 design-to-code，把这张 UI 截图还原成一个 standalone HTML/CSS 页面。
```

## 文件结构

```text
design-to-code/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── asset-handling.md
│   ├── canvas-fit.md
│   ├── visual-error-taxonomy.md
│   ├── framework-detection.md
│   └── frontend-output-patterns.md
├── scripts/
│   ├── detect_project.py
│   └── screenshot_page.py
└── tests/
    └── test_skill_contract.py
```

## 备注

这个 skill 的目标不是让 AI 一次生成完美页面。

它的目标是让 AI 按正确流程工作：

```text
拆解 → 分离资产 → 识别项目 → 选择输出路径 → 写代码 → 验证 → 对比 → 修正
```

真正的还原质量来自后面的截图校准和项目原生验证。

## 验证工具

项目探测是只读的，可先运行：

```bash
python3 scripts/detect_project.py . --strict
```

静态页面截图示例：

```bash
python3 scripts/screenshot_page.py ./index.html ./artifacts/reference.png \
  --width 1440 --height 900 --timeout 15000 --wait-for "main" \
  --disable-animations
```
