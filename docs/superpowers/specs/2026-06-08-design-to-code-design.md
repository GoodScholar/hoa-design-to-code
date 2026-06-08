# design-to-code Skill 升级设计

日期：2026-06-08

## 1. 背景

当前项目中的 skill 名为 `ky-design-to-html`，定位是将 UI 截图、Figma 导出图、设计稿图片等视觉参考还原为 standalone HTML/CSS 页面。它的核心流程包括页面地图、资产分离、画布适配、HTML/CSS 实现、浏览器截图验证和视觉误差修正。

新的目标是将它升级为 `design-to-code`，使其不仅能生成 standalone HTML/CSS，也能在当前目录是 Web 前端项目时，自动识别项目框架和样式体系，并输出符合项目结构的前端框架代码。

## 2. 目标

`design-to-code` 的目标是：

> 将截图、Figma 导出图、设计稿图片等视觉参考，转换为 standalone HTML/CSS，或转换为当前 Web 前端项目中的框架代码。

成功标准：

- 自动判断当前项目应生成框架代码还是 standalone HTML/CSS。
- 在 Web 前端项目中，优先复用项目已有框架、目录、样式体系和组件习惯。
- 在无法安全判断时回退或询问，不盲目写入。
- 保留原有视觉还原质量控制流程：页面地图、资产分离、画布适配、截图验证、误差修正。
- 最终交付时说明识别到的框架、输出路径、资产处理方式、验证结果和未验证项。

## 3. 非目标

第一版不强行支持跨端或非 Web 框架代码生成，例如 Flutter、React Native、uni-app、Taro、小程序等。

如果识别到这些项目，skill 应提示用户当前第一版聚焦 Web 前端，并让用户选择：

- 生成 standalone HTML/CSS preview；或
- 改用适合该框架的实现方式；或
- 明确要求继续按某种目标代码形态输出。

## 4. 名称与定位

- skill 目录名：`design-to-code`
- skill frontmatter name：`design-to-code`
- 显示名：`Design to Code`
- 简短描述：`设计稿转 HTML/CSS 与 Web 前端框架代码`

原 `ky-design-to-html` 视为已升级并更名为 `design-to-code`。

## 5. 总体架构

`design-to-code` 使用双轨流程：

1. Frontend Project Code 路径，作为默认路径。
2. Standalone HTML/CSS 路径，作为回退路径或显式请求路径。

### 5.1 Frontend Project Code 路径

当当前目录看起来是 Web 前端项目时，默认走这条路径。

流程：

1. 读取视觉参考，生成页面地图。
2. 检查项目文件，识别框架与样式体系。
3. 判断应生成页面文件、路由页面、可复用组件、局部组件或 demo / preview 页面。
4. 按项目现有结构实现代码。
5. 使用项目原生命令验证，例如类型检查、lint、测试、构建或本地浏览器截图。
6. 报告生成位置、使用资产、验证结果和视觉差异。

适用场景：

- React、Next.js、Vue、Nuxt、Svelte、SvelteKit、Astro、Angular、Vite 项目。
- 已有 Tailwind、CSS Modules、SCSS、PostCSS、组件库或设计系统的项目。
- 用户要求“把这个设计稿做进项目里”“实现成当前项目的页面/组件”。

### 5.2 Standalone HTML/CSS 路径

以下情况使用 standalone 路径：

- 当前目录不是可识别的前端项目。
- 用户明确要求输出单个 HTML/CSS。
- 用户只想要视觉 preview。
- 框架识别失败。
- 项目结构不清楚，继续写入风险高。

流程沿用原 skill：

1. 页面地图。
2. 资产分离。
3. 画布和 viewport 决策。
4. HTML/CSS 实现。
5. 浏览器截图验证。
6. 视觉误差修正。

## 6. 文件结构设计

目标结构：

```text
design-to-code/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── asset-handling.md
│   ├── visual-error-taxonomy.md
│   ├── framework-detection.md
│   └── frontend-output-patterns.md
└── scripts/
    └── screenshot_page.py
```

### 6.1 `design-to-code/SKILL.md`

主 skill 文件，负责定义整体流程：

- 什么时候使用这个 skill。
- 不直接从设计图跳到代码。
- 双轨输出流程。
- 输入需要确认的信息。
- 项目探测和框架识别。
- 页面地图。
- 资产分离。
- 代码实现。
- 浏览器或项目原生验证。
- 交付报告格式。

它从原 `ky-design-to-html/SKILL.md` 迁移核心内容，并新增 Frontend Project Code 流程。

### 6.2 `design-to-code/references/framework-detection.md`

新增参考文档，沉淀自动识别规则。

覆盖内容：

- React / Vite React 识别信号。
- Next.js 识别信号。
- Vue / Vite Vue 识别信号。
- Nuxt 识别信号。
- Svelte / SvelteKit 识别信号。
- Astro 识别信号。
- Angular 识别信号。
- Tailwind、CSS Modules、SCSS、styled-components、emotion 等样式体系识别。
- 多框架信号冲突时的处理。
- 识别失败时的回退规则。

原则：组合信号判断，不靠单一文件猜测。

### 6.3 `design-to-code/references/frontend-output-patterns.md`

新增参考文档，描述不同项目里应生成什么形态的代码。

覆盖内容：

- 什么时候生成页面。
- 什么时候生成组件。
- 什么时候生成 demo / preview route。
- 什么时候只生成局部组件。
- React、Next、Vue、Nuxt、Svelte、Astro、Angular 的通用输出建议。
- 样式输出策略：Tailwind、CSS Modules、SCSS、global CSS、styled-components、emotion。
- 如何复用项目已有组件库。
- 什么时候必须询问用户目标路径。

原则：优先遵循项目现有结构，不发明新架构。

### 6.4 `design-to-code/references/asset-handling.md`

保留原文档，并补充框架项目中的资产处理：

- standalone HTML/CSS 中资产可放在本地相对目录。
- 前端项目中优先放入现有 assets / public / static / src/assets 目录。
- Next.js、Nuxt、Vite、Astro 等项目中 public 目录和 import asset 的差异。
- 复杂视觉资产仍然不要用 CSS 硬画。

### 6.5 `design-to-code/references/visual-error-taxonomy.md`

基本保留原文档。

只需确保措辞从“HTML 页面”扩展为“HTML/CSS 或框架页面”。

### 6.6 `design-to-code/scripts/screenshot_page.py`

保留原截图脚本。

使用规则：

- standalone HTML/CSS 可以继续使用。
- 框架项目优先使用项目自身 dev server + 浏览器截图。
- 如果没有浏览器工具或 Playwright 环境，不自动安装依赖，向用户说明未验证原因。

### 6.7 `design-to-code/agents/openai.yaml`

更新显示信息：

```yaml
interface:
  display_name: "Design to Code"
  short_description: "设计稿转 HTML/CSS 与 Web 前端框架代码"
  default_prompt: "Use $design-to-code to recreate this UI design as HTML/CSS or framework code with asset separation, project detection, and screenshot validation."
```

## 7. README 改动

根目录 `README.md` 需要同步更新：

- 标题从 `KY Design to HTML Skill` 改为 `Design to Code Skill`。
- 定位从“设计截图转 HTML/CSS”改为“设计稿转 HTML/CSS 与 Web 前端框架代码”。
- 安装路径改成：
  - `~/.claude/skills/design-to-code`
  - `~/.codex/skills/design-to-code`
- 使用示例改成：
  - `Use $design-to-code to recreate this UI design as code.`
  - `使用 design-to-code，把这张设计稿还原成当前项目的前端代码。`
- 文件结构更新为新目录结构。
- 说明默认行为：
  - 当前目录是前端项目时，优先生成框架代码。
  - 无法识别或用户要求静态页面时，生成 standalone HTML/CSS。

## 8. 核心规则

### 8.1 不直接从设计图跳到代码

无论输出 standalone HTML/CSS 还是框架代码，都必须先做：

1. 页面地图。
2. 资产分离。
3. 画布 / viewport 策略。
4. 输出路径判断。
5. 再进入代码实现。

### 8.2 默认优先复用当前项目

如果当前目录是 Web 前端项目，默认生成框架代码，而不是另起一个无关 HTML 文件。

优先级：

1. 沿用项目已有框架。
2. 沿用项目已有目录结构。
3. 沿用项目已有样式体系。
4. 沿用项目已有组件库。
5. 必要时才新增局部组件或样式文件。

不得为了方便视觉还原而绕开项目规范。

### 8.3 识别不确定时先询问

以下情况必须暂停询问：

- 多个框架信号冲突。
- 找不到明确页面或组件输出位置。
- 项目同时存在多套样式体系且无法判断主用方案。
- 用户要求“做进项目里”，但没有说明目标页面、路由或组件位置。
- 识别到跨端框架。

### 8.4 standalone HTML/CSS 是稳定回退路径

在非前端项目、识别失败、用户明确要求静态页面或项目写入风险高时，回退 standalone HTML/CSS。

## 9. 框架识别原则

识别不依赖单一文件，而是组合判断：

1. 包管理与依赖：`package.json` 中的 dependencies / devDependencies。
2. 框架配置文件：`next.config.*`、`nuxt.config.*`、`vite.config.*`、`astro.config.*`、`angular.json`、`svelte.config.*`。
3. 目录结构：`app/`、`pages/`、`src/pages/`、`src/routes/`、`src/app/`、`components/`。
4. 样式体系：`tailwind.config.*`、`postcss.config.*`、`.module.css`、`.module.scss`、`styled-components`、`emotion`、`vanilla-extract`。
5. 组件库或 UI 系统：shadcn/ui、MUI、Ant Design、Chakra UI、Radix UI、Headless UI、项目自定义组件目录。

如果多个信号冲突，skill 不应猜测，应报告识别结果并询问用户选择。

## 10. 错误处理策略

### 10.1 框架识别失败

处理方式：

1. 报告已检查的信号。
2. 说明未能安全识别。
3. 默认回退 standalone HTML/CSS。
4. 如果用户坚持集成项目，询问目标框架和输出路径。

### 10.2 多框架信号冲突

处理方式：

1. 列出候选框架。
2. 标明各自证据。
3. 询问用户目标 app 或目标目录。
4. 不直接猜测。

### 10.3 样式体系冲突

处理方式：

1. 优先使用目标目录附近已有样式。
2. 其次使用项目全局主样式体系。
3. 如果无法判断，询问用户。
4. 不主动引入新样式库。

### 10.4 资产缺失

处理方式：

- logo、插画、产品截图、照片等复杂视觉资产，不用 CSS 硬画。
- 有原始资产时使用原始资产。
- 只有参考图时，可在可行范围内裁切或保留为资产。
- 无法获得资产时使用占位 slot，并在交付报告中说明。
- 不自动调用图片生成、抠图、下载资源，除非用户明确要求。

### 10.5 验证工具不可用

处理方式：

- 不自动安装 Playwright、浏览器或依赖。
- 不伪称已验证。
- 明确说明未截图验证的原因。
- 尽可能运行项目已有验证命令，例如 lint、typecheck、test、build。
- 如果连项目命令也不明确，则说明跳过原因。

## 11. 验证策略

### 11.1 standalone HTML/CSS

优先验证：

1. 使用真实浏览器打开页面。
2. 按参考图尺寸截图。
3. 按用户实际浏览器 viewport 截图。
4. 对比是否存在画布裁切、右下边缘溢出、比例压缩、大面积空带、布局密度偏差、字体颜色圆角阴影偏差。

可用时使用 `design-to-code/scripts/screenshot_page.py`。

### 11.2 前端框架项目

优先验证：

1. 识别项目包管理器。
2. 运行项目已有检查命令，例如 typecheck、lint、test、build。
3. 如果项目能启动，使用本地 dev server + 浏览器截图。
4. 对比目标页面或组件 preview 与设计稿。
5. 根据截图差异迭代修正。

如果验证命令成本较高或需要权限，应先说明并等待用户批准。

## 12. 交付报告格式

完成时报告：

```text
已完成：
- 输出类型：
- 识别到的框架：
- 输出文件：
- 样式方案：
- 资产处理：
- 验证方式：
- 截图 viewport：
- 剩余视觉差异：
- 未验证项：
```

## 13. 实施边界

实施阶段应只修改与本升级直接相关的文件：

- 将 `ky-design-to-html/` 改为 `design-to-code/`。
- 更新主 skill 文档。
- 新增两个 references 文档。
- 更新现有 references 文档中的相关措辞。
- 更新 agents 配置。
- 更新 README。

不做无关重构，不引入新的运行依赖，不修改截图脚本行为，除非后续实施计划明确要求。
