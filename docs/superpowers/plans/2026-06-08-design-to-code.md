# Design to Code Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将现有 `ky-design-to-html` skill 升级并更名为 `design-to-code`，支持设计稿转 standalone HTML/CSS 与 Web 前端框架代码。

**Architecture:** 采用双轨流程：默认识别当前 Web 前端项目并生成框架代码，识别失败或用户要求静态输出时回退 standalone HTML/CSS。主规则写入 `design-to-code/SKILL.md`，框架识别和输出策略拆到两个独立 reference 文档，原资产处理、视觉误差和截图脚本继续复用。

**Tech Stack:** Markdown skill 文档、YAML agent metadata、Python Playwright 截图辅助脚本；不引入新依赖。

---

## File Structure

最终文件结构：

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
README.md
docs/superpowers/specs/2026-06-08-design-to-code-design.md
docs/superpowers/plans/2026-06-08-design-to-code.md
```

职责：

- `design-to-code/SKILL.md`：主 skill 流程，包含双轨策略、输入判断、页面地图、资产分离、项目探测、实现、验证、交付报告。
- `design-to-code/references/framework-detection.md`：Web 前端框架和样式体系识别规则。
- `design-to-code/references/frontend-output-patterns.md`：不同框架项目中页面、组件、preview route、样式文件的输出策略。
- `design-to-code/references/asset-handling.md`：资产分类和放置策略，补充框架项目资产目录规则。
- `design-to-code/references/visual-error-taxonomy.md`：视觉误差分类，措辞扩展到框架页面。
- `design-to-code/scripts/screenshot_page.py`：继续作为 standalone 或 URL 截图辅助脚本，只更新描述文本。
- `design-to-code/agents/openai.yaml`：更新显示名、简介和默认 prompt。
- `README.md`：更新项目说明、安装路径、调用示例和文件结构。

---

### Task 1: Rename Skill Directory

**Files:**
- Rename: `ky-design-to-html/` -> `design-to-code/`

- [ ] **Step 1: Verify source directory exists**

Run:

```bash
test -d ky-design-to-html && test ! -e design-to-code
```

Expected: exit code `0`.

- [ ] **Step 2: Rename the directory**

Run:

```bash
mv ky-design-to-html design-to-code
```

Expected: command exits successfully and `design-to-code/SKILL.md` exists.

- [ ] **Step 3: Verify rename**

Run:

```bash
test -f design-to-code/SKILL.md && test -f design-to-code/agents/openai.yaml
```

Expected: exit code `0`.

- [ ] **Step 4: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add -A
  git commit -m "chore: rename skill to design-to-code"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 2: Replace Main Skill Definition

**Files:**
- Modify: `design-to-code/SKILL.md`

- [ ] **Step 1: Replace `design-to-code/SKILL.md` with the new main skill content**

Write this exact content to `design-to-code/SKILL.md`:

```markdown
---
name: design-to-code
description: Convert visible UI references such as screenshots, exported mockups, Figma frame images, SaaS empty states, dashboards, and landing page screenshots into high-quality standalone HTML/CSS or Web frontend framework code. Use when the user asks to recreate, copy, convert, or implement a visual design as HTML/CSS, a page, route, component, or current-project frontend code. Prefer existing Web frontend project frameworks, styling systems, components, and routes when a project is detected. Fall back to standalone HTML/CSS when no safe frontend project target exists or when the user explicitly asks for a static preview. Do not use for ordinary frontend feature work without a visual reference, designing new pages from text only, backend work, mobile/cross-platform framework implementation, or pure image generation.
---

# Design to Code

## Core Rule

Do not jump directly from image to code.

Treat design recreation as an error-reduction loop:

1. Read the visual reference and produce a page map.
2. Split elements into code-rendered UI and external visual assets.
3. Decide the reference canvas, display viewport, and scaling strategy.
4. Detect whether the current workspace is a Web frontend project.
5. Choose the output track: existing frontend project code or standalone HTML/CSS.
6. Implement the page, route, component, or standalone preview.
7. Render in a real browser or run project-native verification.
8. Compare the result with the reference.
9. Correct specific visual errors and repeat when practical.

The skill exists to avoid cheap-looking output caused by asking the model to solve layout, style, asset creation, framework integration, and validation in one step.

Keep analysis compact. Produce enough page-map and project-detection detail to guide implementation, but do not spend large token budgets describing obvious UI unless the user asks for a detailed teardown.

## Output Tracks

### Track A: Frontend Project Code

Use this track by default when the current workspace is a recognizable Web frontend project.

Examples:

- React or Vite React.
- Next.js.
- Vue or Vite Vue.
- Nuxt.
- Svelte or SvelteKit.
- Astro.
- Angular.
- Web projects using Tailwind, CSS Modules, SCSS, PostCSS, styled-components, emotion, vanilla-extract, or an existing component library.

This track should create or modify code inside the existing project structure. Prefer the project’s existing framework, routing conventions, styling conventions, component library, and asset locations.

### Track B: Standalone HTML/CSS

Use this track when:

- The current workspace is not a recognizable Web frontend project.
- The user explicitly asks for a single HTML/CSS output.
- The user wants only a visual preview.
- Framework detection fails.
- The project structure is unclear and writing into it would be unsafe.

This track keeps the original design-to-HTML workflow: canvas fit, asset separation, HTML/CSS implementation, browser screenshot validation, and visual correction.

## Inputs To Establish

Before implementation, infer or ask only when necessary:

- Visual reference: screenshot, mockup image, Figma export image, browser screenshot, or another concrete visual artifact.
- Reference canvas: use the image dimensions and aspect ratio when available; otherwise choose a reasonable desktop canvas and note it.
- Display viewport: the browser/window size used to preview the result.
- Output type: standalone HTML/CSS, project page, route, component, partial component, or demo/preview route.
- Target project location: infer from the current project only when safe; ask when multiple apps, multiple routes, or ambiguous output locations exist.
- Asset availability: original logos, illustrations, product images, icons, screenshots, or only the reference image.
- Responsive scope: desktop only unless the user asks for mobile or the existing app requires it.

Do not trigger this workflow for a page idea described only in prose. In that case, use normal frontend/product design judgment instead.

## Permission Posture

Default to low permission and local-only work:

- Read the user's visual reference and existing project files.
- Write HTML/CSS/assets inside the project or requested output directory.
- Use existing project dependencies, scripts, and browser/screenshot tooling when available.
- Do not install dependencies, download packages, call image generation, or write global skill directories unless the user explicitly asks or approves.
- If screenshot verification requires unavailable tooling, state the limitation instead of silently skipping validation or expanding permissions.

## Step 1: Page Map

Start by creating a brief page map before writing code. Capture:

- Overall layout: columns, rows, primary regions, approximate ratios.
- Component inventory: top-to-bottom and left-to-right list of visible UI pieces.
- Color system: background, surfaces, borders, text, accents, approximate HEX values.
- Typography: title/body/helper sizes, weights, line-height feel, casing.
- Spacing and shape: density, padding rhythm, border radius, shadow softness.
- Complex visual assets: logo, illustration, product screenshot, 3D visual, people photo, brand hero, empty-state image.

This map becomes the implementation checklist. Keep it concise unless the user explicitly asks for analysis.

## Step 2: Detect Project And Output Track

Before coding, inspect the workspace for Web frontend project signals:

- `package.json` dependencies and scripts.
- Framework configs: `next.config.*`, `nuxt.config.*`, `vite.config.*`, `astro.config.*`, `angular.json`, `svelte.config.*`.
- App structure: `app/`, `pages/`, `src/pages/`, `src/routes/`, `src/app/`, `components/`.
- Styling signals: `tailwind.config.*`, `postcss.config.*`, `.module.css`, `.module.scss`, SCSS, styled-components, emotion, vanilla-extract.
- Component systems: shadcn/ui, MUI, Ant Design, Chakra UI, Radix UI, Headless UI, or project-specific component directories.

Read `references/framework-detection.md` for detailed detection rules.

If detection is clear, use Track A. If detection fails or the user requested static output, use Track B.

Ask before writing when:

- Multiple framework signals conflict.
- The repository is a monorepo and the target app is unclear.
- The output route, page, or component location is unclear.
- Multiple styling systems exist and the target style convention is unclear.
- A cross-platform or non-Web frontend framework is detected, such as Flutter, React Native, uni-app, Taro, or mini-program projects.

For cross-platform or non-Web projects, say that this skill’s first version focuses on Web frontend code and ask whether to generate standalone HTML/CSS preview or use another framework-specific implementation approach.

## Step 3: Asset Separation

Classify each visual element before coding.

Render with code:

- Layout regions, navigation, sidebars, panels, cards, forms, tables, buttons, labels, badges, dividers, text, simple charts, simple icons from an existing icon library.

Treat as assets:

- Logos, complex illustrations, product screenshots, 3D objects, brand key visuals, people photos, detailed empty-state art, complex decorative artwork.

Use this test: if removing the element leaves the page structure intact, it is probably an asset. If removing it breaks the UI skeleton, it is probably code-rendered structure.

Do not hard-draw logos or complex illustrations with CSS or ad hoc SVG. Use existing assets when available. If only the reference image exists, crop or preserve the visual as a separate image when practical. Image generation or image editing is optional and should only be used when the user explicitly requests redrawing, upscaling, or transparent-background asset creation.

For detailed asset decisions, read `references/asset-handling.md`.

## Step 4: Choose Output Shape

For Track A, decide the smallest project-native output that satisfies the user request:

- Full route/page when the design represents a complete screen.
- Component when the design represents a reusable UI section.
- Partial component when the user selected or described one region.
- Demo/preview route when the user wants reviewable visual output but the production destination is not yet known.

Read `references/frontend-output-patterns.md` before choosing a project output shape.

For Track B, choose a standalone file or small static folder. Use semantic HTML and CSS unless the user asks for a different static structure.

## Step 5: Set Canvas Fit

Before detailed styling, decide how the recreated design should fit the browser.

For screenshot recreation, distinguish:

- Reference canvas: the artboard being copied, usually the source image width/height.
- Display viewport: the user's current browser window or screenshot viewport.

Do not let a fixed-size desktop mockup overflow, crop, float in a corner, or compress into the browser by accident.

If the output is a standalone HTML preview of a large design, prefer a responsive fixed-aspect-ratio stage. Build inside the stage with percentages, grid tracks, and container-relative sizing when practical:

```css
html,
body {
  width: 100%;
  height: 100%;
  margin: 0;
}

.preview-shell {
  width: 100vw;
  height: 100vh;
  display: grid;
  place-items: center;
  overflow: hidden;
  background: #000;
}

.design-stage {
  width: min(100vw, calc(100vh * 2048 / 1243));
  max-height: 100vh;
  aspect-ratio: 2048 / 1243;
  position: relative;
  overflow: hidden;
}
```

Use this pattern when the page is primarily a visual reproduction and does not need a production responsive layout.

If the implementation already uses a fixed-pixel artboard, never apply `transform: scale(...)` directly to the centered canvas without also sizing its layout box. CSS transforms change the visual size but not the layout size, which causes large black margins, off-center previews, and clipped right/bottom edges.

Use a three-layer pattern instead:

```css
html,
body {
  width: 100%;
  height: 100%;
  margin: 0;
}

:root {
  --scale: 1;
}

.preview-shell {
  width: 100vw;
  height: 100vh;
  display: grid;
  place-items: center;
  overflow: hidden;
  background: #000;
}

.scale-frame {
  position: relative;
}

.design-canvas {
  width: 2048px;
  height: 1243px;
  transform: scale(var(--scale));
  transform-origin: top left;
}
```

```html
<div class="preview-shell">
  <div class="scale-frame">
    <main class="design-canvas">...</main>
  </div>
</div>
<script>
  const designWidth = 2048;
  const designHeight = 1243;
  const frame = document.querySelector(".scale-frame");

  function fitCanvas() {
    const scale = Math.min(1, innerWidth / designWidth, innerHeight / designHeight);
    frame.style.width = `${designWidth * scale}px`;
    frame.style.height = `${designHeight * scale}px`;
    document.documentElement.style.setProperty("--scale", scale);
  }

  addEventListener("resize", fitCanvas);
  fitCanvas();
</script>
```

In the fixed-pixel pattern, `.scale-frame` provides the scaled layout size; `.design-canvas` provides the unscaled reference coordinate system. This keeps the preview centered and fully visible.

The fixed-pixel example caps scale at `1` to avoid blurry upscaling. Remove that cap only when the user wants the preview to fill a larger display.

Use these stage patterns for visual previews and pixel-oriented recreation. For real responsive app screens, implement responsive layout normally, but still preserve the reference aspect ratio at the target breakpoint before adding other breakpoints.

## Step 6: Build The Code

Implement the first pass as structure-first:

- Match page proportions and alignment before polishing details.
- Match the reference canvas dimensions or aspect ratio before tuning individual components.
- Create stable dimensions for repeated UI units, toolbars, cards, and asset slots so images do not resize the layout.
- Use `object-fit`, explicit width/height, max constraints, and transparent placeholders for asset slots.
- Prefer the repo's existing framework, component patterns, styles, and icon libraries.
- If building a standalone artifact, choose simple semantic HTML/CSS or a minimal app structure appropriate to the user's request.

For Track A:

- Reuse existing components when their visual contract fits the reference.
- Do not introduce a new framework, component library, styling library, router, build tool, or package manager.
- Keep new components focused and local to the target page unless reuse is clearly required.
- Follow local naming, file layout, import style, and comment density.

For Track B:

- Keep the artifact self-contained unless separate assets are needed.
- Prefer simple semantic HTML and CSS.
- Preserve the reference canvas and intended viewport.

Asset placeholders are acceptable in the first pass if real assets are not available. Label them in code only when useful; do not add visible explanatory text to the UI unless the design shows it.

## Step 7: Render And Verify

After implementation, render the result in a real browser when practical.

For Track A:

- Identify the package manager and project scripts.
- Prefer existing scripts such as `typecheck`, `lint`, `test`, `build`, or framework-native validation.
- If the app can be launched locally, use the project dev server and capture or inspect the target route.
- Do not install missing tools or dependencies without user approval.

For Track B:

- Use the reference canvas dimensions for fidelity screenshots when possible.
- Also test the intended display viewport when the user will open the HTML in a different-sized browser.
- Use `scripts/screenshot_page.py` for simple static pages if Python Playwright is already available.

Always inspect the rendered screenshot when screenshot tooling is available. Code review alone is insufficient for visual recreation.

Before comparing details, verify canvas fit:

- The whole reference canvas is visible unless intentional scrolling is part of the target.
- The preview is centered in the display viewport.
- There is no unexpected large empty band around the design.
- The right and bottom edges are not clipped.
- UI elements are not compressed differently on the x and y axes.

If screenshot verification cannot run because of missing tools, sandbox limits, or dependency issues, clearly tell the user what was not verified and why. Do not install Playwright or browsers just to satisfy this step unless the user approves.

## Step 8: Compare And Correct

Compare the browser screenshot to the reference by region. Convert "doesn't look right" into concrete corrections:

- Canvas fit, aspect ratio, scaling, crop, overflow, or unwanted compression.
- Element position, width, height, alignment, margin, or padding.
- Font size, weight, line height, color, wrapping, or hierarchy.
- Surface, border, shadow, radius, opacity, or background mismatch.
- Asset size, crop, resolution, aspect ratio, or style mismatch.
- Overall density: too loose, too cramped, too heavy, too empty.
- Responsive breakage when mobile/tablet scope is required.

Read `references/visual-error-taxonomy.md` when the page looks close but still feels cheap or off.

Iterate: edit, render, screenshot, compare again. Stop when remaining differences are either minor, blocked by missing assets, or outside the requested scope.

## Delivery

When finishing, report:

- Output type: framework code or standalone HTML/CSS.
- Detected framework and styling system, or why no framework was used.
- Files created or modified.
- Which assets were used, missing, cropped, or represented by placeholders.
- What commands, viewport(s), screenshots, or manual checks were used for verification.
- Any remaining visual gaps or unverified assumptions.

Do not imply pixel-perfect fidelity unless screenshot comparison supports it.
```

Expected: `design-to-code/SKILL.md` has frontmatter `name: design-to-code` and includes both `Track A: Frontend Project Code` and `Track B: Standalone HTML/CSS`.

- [ ] **Step 2: Verify main skill text**

Run:

```bash
grep -n "name: design-to-code" design-to-code/SKILL.md && \
grep -n "Track A: Frontend Project Code" design-to-code/SKILL.md && \
grep -n "Track B: Standalone HTML/CSS" design-to-code/SKILL.md && \
grep -n "references/framework-detection.md" design-to-code/SKILL.md && \
grep -n "references/frontend-output-patterns.md" design-to-code/SKILL.md
```

Expected: every `grep` prints at least one matching line.

- [ ] **Step 3: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add design-to-code/SKILL.md
  git commit -m "feat: define design-to-code skill workflow"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 3: Add Framework Detection Reference

**Files:**
- Create: `design-to-code/references/framework-detection.md`

- [ ] **Step 1: Create framework detection reference**

Write this exact content to `design-to-code/references/framework-detection.md`:

```markdown
# Framework Detection

Use this reference before generating project-integrated frontend code.

## Core Principle

Do not identify a framework from one signal alone when writing into an existing project.

Use a combination of:

1. Dependencies.
2. Configuration files.
3. Directory structure.
4. Existing source files.
5. Styling conventions.
6. Package scripts.

If signals conflict, report the evidence and ask the user which app, package, or framework is the target.

## Detection Checklist

Start with low-cost local reads:

- `package.json`
- lockfiles: `package-lock.json`, `npm-shrinkwrap.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lockb`, `bun.lock`
- framework configs
- top-level app directories
- nearby source files in the intended target area

Do not install dependencies or run package manager commands just to detect a framework.

## Package Manager Signals

Use lockfiles and package manager metadata only to choose commands, not to decide the UI framework by themselves.

- `pnpm-lock.yaml` usually means use `pnpm`.
- `yarn.lock` usually means use `yarn`.
- `package-lock.json` or `npm-shrinkwrap.json` usually means use `npm`.
- `bun.lockb` or `bun.lock` usually means use `bun`.
- `packageManager` in `package.json` overrides lockfile guesses when present.

If multiple lockfiles exist, prefer `packageManager` in `package.json`; otherwise ask before running install/build commands.

## React

Strong signals:

- `react` and `react-dom` in `package.json`.
- JSX or TSX files such as `.jsx` or `.tsx`.
- Components under `src/components`, `components`, or feature directories.

Vite React signals:

- `vite` plus `@vitejs/plugin-react` or `@vitejs/plugin-react-swc`.
- `vite.config.ts`, `vite.config.js`, or `vite.config.mjs`.
- `src/main.tsx`, `src/main.jsx`, `src/App.tsx`, or `src/App.jsx`.

Output preference:

- Follow existing component and route structure.
- Use `.tsx` when the project already uses TypeScript.
- Use existing CSS, CSS Modules, Tailwind, or styling library conventions.

## Next.js

Strong signals:

- `next` in `package.json`.
- `next.config.js`, `next.config.mjs`, or `next.config.ts`.
- `app/`, `src/app/`, `pages/`, or `src/pages/`.

Router detection:

- App Router: `app/layout.*`, `app/page.*`, `src/app/layout.*`, or `src/app/page.*`.
- Pages Router: `pages/_app.*`, `pages/index.*`, `src/pages/_app.*`, or `src/pages/index.*`.

Output preference:

- App Router full page: create or modify `app/<route>/page.tsx` or `src/app/<route>/page.tsx`.
- Pages Router full page: create or modify `pages/<route>.tsx` or `src/pages/<route>.tsx`.
- Component: use existing component directories.
- Assets: prefer `public/` for URL-addressed static files unless the project already imports assets from `src/assets`.

Ask when both App Router and Pages Router exist and the target route is unclear.

## Vue

Strong signals:

- `vue` in `package.json`.
- `.vue` single-file components.
- `src/main.ts` or `src/main.js` creating a Vue app.

Vite Vue signals:

- `vite` plus `@vitejs/plugin-vue`.
- `vite.config.ts`, `vite.config.js`, or `vite.config.mjs`.

Output preference:

- Use `.vue` single-file components.
- Follow existing `<script setup>` vs Options API style.
- Reuse scoped styles if nearby components use `<style scoped>`.
- Use project router conventions when adding a page.

## Nuxt

Strong signals:

- `nuxt` in `package.json`.
- `nuxt.config.ts`, `nuxt.config.js`, or `nuxt.config.mjs`.
- `pages/`, `components/`, `layouts/`, `app.vue`, or `server/` in a Nuxt-style layout.

Output preference:

- Full page: `pages/<route>.vue` when the app uses pages routing.
- Component: `components/<Name>.vue` or an existing feature component directory.
- Assets: use `public/` for static URL assets or `assets/` for processed assets, following existing usage.

Ask when the project has Nuxt and a separate plain Vue app in the same repository.

## Svelte And SvelteKit

Svelte signals:

- `svelte` in `package.json`.
- `svelte.config.js` or `svelte.config.ts`.
- `.svelte` components.

SvelteKit signals:

- `@sveltejs/kit` in `package.json`.
- `src/routes/+page.svelte`, `src/routes/+layout.svelte`, or `src/app.html`.

Output preference:

- SvelteKit page: `src/routes/<route>/+page.svelte`.
- Component: `src/lib/` or existing component directories.
- Use existing style conventions inside `.svelte` files.

## Astro

Strong signals:

- `astro` in `package.json`.
- `astro.config.mjs`, `astro.config.js`, or `astro.config.ts`.
- `src/pages`, `src/layouts`, or `.astro` files.

Output preference:

- Full page: `src/pages/<route>.astro`.
- Component: `src/components/<Name>.astro` or framework component if the project already uses React/Vue/Svelte islands.
- Assets: follow existing `public/` or `src/assets` usage.

Ask before introducing a new client framework island.

## Angular

Strong signals:

- `@angular/core` in `package.json`.
- `angular.json`.
- `src/app/app.module.ts`, `src/app/app.config.ts`, or Angular component files.

Output preference:

- Use existing Angular component patterns.
- Generate component template, stylesheet, and TypeScript files only in the existing Angular style.
- Do not introduce React/Vue-style components.

Ask when the route/module target is unclear.

## Styling System Detection

### Tailwind CSS

Signals:

- `tailwindcss` in `package.json`.
- `tailwind.config.js`, `tailwind.config.ts`, `tailwind.config.cjs`, or `tailwind.config.mjs`.
- Existing class-heavy markup with utilities such as `flex`, `grid`, `px-`, `text-`, `bg-`, `rounded-`, `shadow-`.

Preference:

- Use Tailwind utilities if the surrounding code does.
- Do not invent new design tokens unless the project already uses them.

### CSS Modules

Signals:

- Files named `*.module.css`, `*.module.scss`, `*.module.sass`, or `*.module.less`.
- Imports such as `import styles from './Component.module.css'`.

Preference:

- Create a colocated module file for new components when nearby components use modules.

### SCSS / Sass

Signals:

- `sass` in `package.json`.
- `.scss` or `.sass` files.

Preference:

- Follow existing global vs module usage.
- Do not add Sass if the project only uses plain CSS.

### CSS-in-JS

Signals:

- `styled-components`, `@emotion/react`, `@emotion/styled`, or `@vanilla-extract/css` in `package.json`.
- Existing styled component declarations or vanilla-extract style files.

Preference:

- Use CSS-in-JS only when the target area already uses it.
- Do not add a new CSS-in-JS library.

## Component Library Detection

Look for dependencies and imports from:

- shadcn/ui or local `components/ui`.
- MUI: `@mui/material`.
- Ant Design: `antd`.
- Chakra UI: `@chakra-ui/react`.
- Radix UI: `@radix-ui/*`.
- Headless UI: `@headlessui/react` or `@headlessui/vue`.

Use existing library components only when they help match the design. Do not force a library component if plain markup is simpler and better matches the visual reference.

## Conflict Handling

Ask before writing when:

- More than one app exists in a monorepo.
- Next.js and Vite signals both exist at the same level.
- Nuxt and plain Vue signals both exist at the same level.
- Multiple styling systems are used and the target area is unclear.
- The detected framework is cross-platform or non-Web.

Report conflicts like this:

```text
I found multiple possible frontend targets:
- Next.js: evidence ...
- Vite React: evidence ...
Which target should receive the generated design implementation?
```

## Detection Failure

If no safe Web frontend target is found:

1. State which signals were checked.
2. Explain that project-integrated output is unsafe.
3. Fall back to standalone HTML/CSS unless the user provides a target framework and output path.
```

Expected: file exists and includes sections for React, Next.js, Vue, Nuxt, Svelte, Astro, Angular, styling detection, conflict handling, and detection failure.

- [ ] **Step 2: Verify reference content**

Run:

```bash
grep -n "# Framework Detection" design-to-code/references/framework-detection.md && \
grep -n "## Next.js" design-to-code/references/framework-detection.md && \
grep -n "## Styling System Detection" design-to-code/references/framework-detection.md && \
grep -n "## Conflict Handling" design-to-code/references/framework-detection.md
```

Expected: every `grep` prints at least one matching line.

- [ ] **Step 3: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add design-to-code/references/framework-detection.md
  git commit -m "docs: add frontend framework detection reference"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 4: Add Frontend Output Patterns Reference

**Files:**
- Create: `design-to-code/references/frontend-output-patterns.md`

- [ ] **Step 1: Create frontend output patterns reference**

Write this exact content to `design-to-code/references/frontend-output-patterns.md`:

```markdown
# Frontend Output Patterns

Use this reference after framework detection and before writing project-integrated frontend code.

## Core Principle

Generate the smallest project-native output that satisfies the request.

Prefer, in order:

1. Existing target file when the user selected or named one.
2. Existing route/page convention when the design is a full screen.
3. Existing component convention when the design is a reusable section.
4. A demo or preview route when visual review is needed but the production destination is unclear.
5. Standalone HTML/CSS when project integration is unsafe.

Do not invent a new architecture, router, styling system, component library, or package manager.

## Choosing Output Shape

### Full Page Or Route

Use when:

- The reference shows a complete screen.
- The user asks to implement a page.
- The design includes page-level navigation, hero, dashboard, settings page, landing page, or full empty state.

Output should include the route/page file and any local components needed to keep the file readable.

### Reusable Component

Use when:

- The reference shows a card, form, modal, pricing block, navigation item, table section, or isolated UI region.
- The user asks for a component.
- The same visual unit is likely to appear in multiple places.

Keep the component API minimal. Do not add props until the user or surrounding code requires them.

### Partial Component

Use when:

- The user selected one area of an existing page.
- The design is meant to replace one visible region.
- The surrounding route already exists.

Modify only the target region and its directly related styles.

### Demo Or Preview Route

Use when:

- The user wants visual review in the real app shell.
- The production route is unknown.
- The design is exploratory but should still use the project framework.

Name the route clearly, such as `/design-preview` or an existing project preview convention. Ask before adding a preview route if the repository has strict routing rules.

## React / Vite React

Preferred files:

- Component: `src/components/<Name>.tsx` or the existing component directory.
- Page-like screen: follow existing router setup; common Vite apps may use `src/App.tsx` or a router directory.
- Styles: existing Tailwind classes, CSS Modules, SCSS, or global CSS according to nearby files.

Rules:

- Use TypeScript when the project uses `.tsx`.
- Keep presentational components simple.
- Avoid adding state unless the design shows interactive states that must be demonstrated.

## Next.js

Preferred files:

- App Router page: `app/<route>/page.tsx` or `src/app/<route>/page.tsx`.
- App Router component: colocated component or shared `components/` when existing patterns support it.
- Pages Router page: `pages/<route>.tsx` or `src/pages/<route>.tsx`.
- Static assets: `public/` for URL-based assets.

Rules:

- Preserve server/client boundaries.
- Add `"use client"` only when interactivity or client hooks are required.
- Do not use browser-only APIs in server components.

## Vue / Vite Vue

Preferred files:

- Component: `src/components/<Name>.vue` or existing feature component directory.
- Page: follow existing router views, commonly `src/views/<Name>.vue` or `src/pages/<Name>.vue`.
- Styles: `<style scoped>`, CSS Modules, Tailwind, or existing global styles.

Rules:

- Use `<script setup>` when nearby components use it.
- Avoid introducing Options API into Composition API projects, and vice versa.

## Nuxt

Preferred files:

- Page: `pages/<route>.vue`.
- Component: `components/<Name>.vue` or existing feature component directory.
- Assets: `public/` for direct URLs, `assets/` for processed imports.

Rules:

- Follow Nuxt auto-import conventions already used by the project.
- Do not add plugins or modules for visual recreation.

## Svelte / SvelteKit

Preferred files:

- SvelteKit page: `src/routes/<route>/+page.svelte`.
- Component: `src/lib/<Name>.svelte` or existing component directory.
- Styles: local `<style>` blocks unless the project uses a utility or global system.

Rules:

- Keep component state minimal.
- Use existing stores only if the surrounding app already requires them.

## Astro

Preferred files:

- Page: `src/pages/<route>.astro`.
- Component: `src/components/<Name>.astro`.
- Framework island: only use React/Vue/Svelte components if the project already uses that integration and the design needs it.

Rules:

- Prefer static Astro markup for static visual recreation.
- Avoid client hydration unless interaction is required.

## Angular

Preferred files:

- Component TypeScript: `src/app/<feature>/<name>.component.ts`.
- Template: `src/app/<feature>/<name>.component.html`.
- Stylesheet: `src/app/<feature>/<name>.component.css` or `.scss`, matching the project.
- Route registration: only modify routing when the user asked for a navigable page and the target route is clear.

Rules:

- Follow standalone component vs NgModule conventions already present.
- Do not mix Angular Material or other UI libraries unless the project already uses them and they fit the design.

## Styling Strategy

### Tailwind

Use Tailwind when the target area already uses utility classes.

- Prefer existing theme tokens and class patterns.
- Keep class lists readable through component decomposition.
- Do not edit Tailwind config unless a required token already belongs in the project design system and the user approves.

### CSS Modules

Use CSS Modules when nearby components import `*.module.css` or `*.module.scss`.

- Colocate the module with the component.
- Use semantic class names based on UI structure.
- Keep visual constants in CSS custom properties only when it improves readability.

### SCSS

Use SCSS when the project already uses it.

- Follow existing nesting depth and variable conventions.
- Do not introduce global SCSS for a local component unless that is the project pattern.

### Global CSS

Use global CSS only when the project is already organized that way or for standalone HTML/CSS.

- Scope class names to the feature to avoid collisions.
- Avoid resetting unrelated app styles.

### CSS-in-JS

Use styled-components, emotion, or vanilla-extract only when the target area already uses that system.

- Do not add a new CSS-in-JS dependency.
- Keep style definitions close to the component when that is the local convention.

## Asset Placement

Prefer existing asset conventions:

- Next.js and many public-web apps: `public/` for direct URL assets.
- Vite React/Vue/Svelte: `src/assets/` for imported assets or `public/` for direct URLs, matching nearby files.
- Nuxt: `public/` for static URLs and `assets/` for processed assets.
- Astro: `public/` or `src/assets/`, matching nearby files.
- Angular: commonly `src/assets/`.

Do not move unrelated assets. Do not download or generate assets without approval.

## Verification Targets

For project-integrated output, prefer this order:

1. Typecheck when available.
2. Lint when available.
3. Unit/component tests when relevant and existing.
4. Build when not too expensive.
5. Dev server plus browser screenshot when practical.

Report any skipped verification and the reason.
```

Expected: file exists and includes output shape, framework-specific output patterns, styling strategy, asset placement, and verification targets.

- [ ] **Step 2: Verify reference content**

Run:

```bash
grep -n "# Frontend Output Patterns" design-to-code/references/frontend-output-patterns.md && \
grep -n "## Choosing Output Shape" design-to-code/references/frontend-output-patterns.md && \
grep -n "## Next.js" design-to-code/references/frontend-output-patterns.md && \
grep -n "## Styling Strategy" design-to-code/references/frontend-output-patterns.md && \
grep -n "## Verification Targets" design-to-code/references/frontend-output-patterns.md
```

Expected: every `grep` prints at least one matching line.

- [ ] **Step 3: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add design-to-code/references/frontend-output-patterns.md
  git commit -m "docs: add frontend output patterns reference"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 5: Update Asset Handling Reference

**Files:**
- Modify: `design-to-code/references/asset-handling.md`

- [ ] **Step 1: Replace title and opening paragraph**

Replace the first three lines with:

```markdown
# Asset Handling

Use this reference when a design contains logos, illustrations, product screenshots, hero images, empty-state art, 3D visuals, or other non-UI artwork in either standalone HTML/CSS or Web frontend framework output.
```

Expected: opening paragraph mentions both standalone HTML/CSS and Web frontend framework output.

- [ ] **Step 2: Insert framework asset placement section after Preferred Asset Paths**

After this existing paragraph:

```markdown
If the available reference image is too low-resolution for a clean crop, preserve the layout slot and report the asset quality gap instead of pretending the final result is production-ready.
```

Insert:

```markdown
## Framework Project Asset Locations

When generating code inside a Web frontend project, place new assets according to existing project conventions.

Preferred defaults when the project does not show a stronger local pattern:

- Next.js: use `public/` for assets referenced by URL; use imported assets only when the project already does that.
- Vite React, Vite Vue, and Svelte apps: use `src/assets/` for imported assets or `public/` for direct URL assets, matching nearby files.
- Nuxt: use `public/` for direct URL assets and `assets/` for processed imports.
- Astro: use `public/` or `src/assets/`, matching nearby files.
- Angular: use `src/assets/` unless the project has a different configured assets path.

Do not create a new asset convention just for the recreated design. Do not move unrelated existing assets.
```

Expected: the file now has a `## Framework Project Asset Locations` section.

- [ ] **Step 3: Verify asset reference update**

Run:

```bash
grep -n "Web frontend framework output" design-to-code/references/asset-handling.md && \
grep -n "## Framework Project Asset Locations" design-to-code/references/asset-handling.md && \
grep -n "Next.js" design-to-code/references/asset-handling.md
```

Expected: every `grep` prints at least one matching line.

- [ ] **Step 4: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add design-to-code/references/asset-handling.md
  git commit -m "docs: expand asset handling for frontend projects"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 6: Update Visual Taxonomy And Screenshot Script Wording

**Files:**
- Modify: `design-to-code/references/visual-error-taxonomy.md`
- Modify: `design-to-code/scripts/screenshot_page.py`

- [ ] **Step 1: Update visual taxonomy opening**

In `design-to-code/references/visual-error-taxonomy.md`, replace:

```markdown
Use this reference after browser screenshot verification when the result is functional but does not yet match the reference or feels lower quality.
```

With:

```markdown
Use this reference after browser screenshot verification when the standalone HTML/CSS or framework-rendered result is functional but does not yet match the reference or feels lower quality.
```

Expected: the file explicitly applies to standalone and framework-rendered results.

- [ ] **Step 2: Update screenshot script description**

In `design-to-code/scripts/screenshot_page.py`, replace:

```python
        description="Capture a Chromium screenshot for design-to-HTML validation."
```

With:

```python
        description="Capture a Chromium screenshot for design-to-code validation."
```

Expected: script help text uses `design-to-code`.

- [ ] **Step 3: Verify wording updates**

Run:

```bash
grep -n "framework-rendered result" design-to-code/references/visual-error-taxonomy.md && \
grep -n "design-to-code validation" design-to-code/scripts/screenshot_page.py
```

Expected: every `grep` prints at least one matching line.

- [ ] **Step 4: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add design-to-code/references/visual-error-taxonomy.md design-to-code/scripts/screenshot_page.py
  git commit -m "docs: update validation wording for design-to-code"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 7: Update Agent Metadata

**Files:**
- Modify: `design-to-code/agents/openai.yaml`

- [ ] **Step 1: Replace agent metadata**

Write this exact content to `design-to-code/agents/openai.yaml`:

```yaml
interface:
  display_name: "Design to Code"
  short_description: "设计稿转 HTML/CSS 与 Web 前端框架代码"
  default_prompt: "Use $design-to-code to recreate this UI design as HTML/CSS or framework code with asset separation, project detection, and screenshot validation."
```

Expected: metadata uses `Design to Code` and `$design-to-code`.

- [ ] **Step 2: Verify metadata**

Run:

```bash
grep -n "display_name: \"Design to Code\"" design-to-code/agents/openai.yaml && \
grep -n "\$design-to-code" design-to-code/agents/openai.yaml
```

Expected: every `grep` prints at least one matching line.

- [ ] **Step 3: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add design-to-code/agents/openai.yaml
  git commit -m "chore: update design-to-code agent metadata"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 8: Replace README

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Replace README content**

Write this exact content to `README.md`:

```markdown
# Design to Code Skill

Design to Code 是一个面向 Codex / Claude 的设计稿转代码 skill。

它不是 UI 生图 skill。它主要面向已有 UI 截图、Figma 导出图、设计稿图片或浏览器截图，将视觉参考还原为：

- standalone HTML/CSS 页面；或
- 当前 Web 前端项目中的页面、路由、组件或 preview。

它适合用在这类场景：

- 给 AI 一张 UI 截图，让它还原成 HTML/CSS。
- 把 landing page 设计稿做成静态网页。
- 把 SaaS 页面、后台页面、空状态页面还原成前端页面。
- 在 React、Next.js、Vue、Nuxt、Svelte、Astro、Angular、Vite 等 Web 前端项目中，根据设计稿生成项目代码。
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
- 当前目录是否是 Web 前端项目。
- 如果是前端项目，应该沿用什么框架、目录、样式体系和组件库。
- 如果不是前端项目，是否回退为 standalone HTML/CSS。
- 写完后应该如何验证和修正视觉误差。

核心流程是：

1. 先拆解页面地图。
2. 分离代码结构和视觉资产。
3. 自动识别 Web 前端项目和样式体系。
4. 选择输出路径：框架代码或 standalone HTML/CSS。
5. 设置设计稿画布和浏览器展示比例。
6. 写代码。
7. 浏览器截图或项目原生命令验证。
8. 对比修正视觉误差。

## 默认行为

Design to Code 使用双轨流程：

### 当前目录是 Web 前端项目

默认优先生成项目内代码。

它会尝试识别：

- React / Vite React
- Next.js
- Vue / Vite Vue
- Nuxt
- Svelte / SvelteKit
- Astro
- Angular
- Tailwind、CSS Modules、SCSS、styled-components、emotion 等样式体系
- shadcn/ui、MUI、Ant Design、Chakra UI、Radix UI、Headless UI 或项目自定义组件库

识别成功后，skill 会优先沿用项目现有结构，而不是另起一个无关 HTML 文件。

### 当前目录不是可识别前端项目

默认回退到 standalone HTML/CSS。

这种模式保留原来的视觉还原流程：

```text
拆解 → 分离资产 → 设置画布 → 写 HTML/CSS → 截图 → 对比 → 修正
```

### 识别不确定时

如果出现多框架信号冲突、monorepo 目标不清楚、样式体系冲突、输出路径不明确，skill 应该先询问，不盲目写入。

第一版聚焦 Web 前端。识别到 Flutter、React Native、uni-app、Taro、小程序等跨端或非 Web 项目时，应提示用户选择 standalone HTML/CSS preview 或改用更适合目标框架的实现方式。

## 安装方法

### Codex

把 `design-to-code` 文件夹复制到：

```bash
~/.codex/skills/design-to-code
```

### Claude

把 `design-to-code` 文件夹复制到：

```bash
~/.claude/skills/design-to-code
```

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
│   ├── visual-error-taxonomy.md
│   ├── framework-detection.md
│   └── frontend-output-patterns.md
└── scripts/
    └── screenshot_page.py
```

## 备注

这个 skill 的目标不是让 AI 一次生成完美页面。

它的目标是让 AI 按正确流程工作：

```text
拆解 → 分离资产 → 识别项目 → 选择输出路径 → 写代码 → 验证 → 对比 → 修正
```

真正的还原质量来自后面的截图校准和项目原生验证。

原 `ky-design-to-html` 已升级并更名为 `design-to-code`。
```

Expected: README title is `Design to Code Skill` and install paths use `design-to-code`.

- [ ] **Step 2: Verify README**

Run:

```bash
grep -n "# Design to Code Skill" README.md && \
grep -n "~/.claude/skills/design-to-code" README.md && \
grep -n "\$design-to-code" README.md && \
grep -n "原 .*ky-design-to-html.*design-to-code" README.md
```

Expected: every `grep` prints at least one matching line.

- [ ] **Step 3: Commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git add README.md
  git commit -m "docs: update README for design-to-code"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, a commit is created.

---

### Task 9: Final Consistency Verification

**Files:**
- Verify: `README.md`
- Verify: `design-to-code/SKILL.md`
- Verify: `design-to-code/agents/openai.yaml`
- Verify: `design-to-code/references/*.md`
- Verify: `design-to-code/scripts/screenshot_page.py`

- [ ] **Step 1: Verify old skill directory is gone**

Run:

```bash
test ! -e ky-design-to-html && test -d design-to-code
```

Expected: exit code `0`.

- [ ] **Step 2: Verify required files exist**

Run:

```bash
test -f design-to-code/SKILL.md && \
test -f design-to-code/agents/openai.yaml && \
test -f design-to-code/references/asset-handling.md && \
test -f design-to-code/references/visual-error-taxonomy.md && \
test -f design-to-code/references/framework-detection.md && \
test -f design-to-code/references/frontend-output-patterns.md && \
test -f design-to-code/scripts/screenshot_page.py
```

Expected: exit code `0`.

- [ ] **Step 3: Verify no stale public naming remains in primary docs**

Run:

```bash
if grep -R "KY Design to HTML\|ky-design-to-html\|design-to-HTML" README.md design-to-code; then
  echo "Stale names found. Only the README compatibility sentence may mention ky-design-to-html."
  exit 1
fi
```

Expected: this command may fail because README intentionally contains the compatibility sentence `原 ky-design-to-html 已升级并更名为 design-to-code` and `SKILL.md` may contain no old name. If it fails only for the README compatibility sentence, accept it and continue. If it finds old names elsewhere, replace them with `Design to Code`, `design-to-code`, or `design-to-code validation` as appropriate.

- [ ] **Step 4: Verify no unfinished-marker text exists**

Run:

```bash
python3 - <<'PY'
from pathlib import Path
patterns = [
    'T' + 'BD',
    'TO' + 'DO',
    '待' + '定',
    '未' + '定',
    'PLACE' + 'HOLDER',
    'fill in ' + 'details',
    'implement ' + 'later',
]
paths = [Path('README.md'), Path('design-to-code'), Path('docs/superpowers/specs/2026-06-08-design-to-code-design.md'), Path('docs/superpowers/plans/2026-06-08-design-to-code.md')]
files = []
for path in paths:
    if path.is_dir():
        files.extend(p for p in path.rglob('*') if p.is_file())
    elif path.exists():
        files.append(path)
found = False
for file in files:
    text = file.read_text(errors='ignore')
    for index, line in enumerate(text.splitlines(), 1):
        if any(pattern in line for pattern in patterns):
            print(f'{file}:{index}: {line}')
            found = True
if found:
    raise SystemExit(1)
PY
```

Expected: no matches and exit code `0`.

- [ ] **Step 5: Verify YAML parses with Python when PyYAML is available**

Run:

```bash
python3 - <<'PY'
from pathlib import Path
p = Path('design-to-code/agents/openai.yaml')
text = p.read_text()
try:
    import yaml
except ImportError:
    print('PyYAML not installed; skipped YAML parse')
    raise SystemExit(0)
data = yaml.safe_load(text)
assert data['interface']['display_name'] == 'Design to Code'
assert '$design-to-code' in data['interface']['default_prompt']
print('YAML metadata OK')
PY
```

Expected: either `YAML metadata OK` or `PyYAML not installed; skipped YAML parse`.

- [ ] **Step 6: Verify screenshot script syntax**

Run:

```bash
python3 -m py_compile design-to-code/scripts/screenshot_page.py
```

Expected: command exits successfully.

- [ ] **Step 7: List final files for review**

Run:

```bash
find design-to-code -maxdepth 3 -type f | sort
```

Expected output includes exactly these skill files:

```text
design-to-code/SKILL.md
design-to-code/agents/openai.yaml
design-to-code/references/asset-handling.md
design-to-code/references/framework-detection.md
design-to-code/references/frontend-output-patterns.md
design-to-code/references/visual-error-taxonomy.md
design-to-code/scripts/screenshot_page.py
```

- [ ] **Step 8: Final commit if repository supports git**

Run:

```bash
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git status --short
  git add -A
  git commit -m "chore: verify design-to-code skill migration"
fi
```

Expected: in this current workspace there is no git repository, so no commit is created. In a git checkout, either no final commit is needed because all changes were already committed, or a small verification/docs commit is created.

---

## Self-Review

### Spec coverage

- Skill name `design-to-code`: covered by Tasks 1, 2, 7, and 8.
- Double-track architecture: covered by Task 2 main skill content and README in Task 8.
- Web frontend framework detection: covered by Task 3 and referenced from Task 2.
- Frontend output patterns: covered by Task 4 and referenced from Task 2.
- Asset handling in framework projects: covered by Task 5.
- Visual validation wording: covered by Task 6.
- Agent metadata: covered by Task 7.
- README installation and usage updates: covered by Task 8.
- Verification and no-placeholder checks: covered by Task 9.
- No new dependencies: every task only writes Markdown/YAML or edits existing Python text.

### Placeholder scan

This plan avoids unfinished-marker text and vague instructions. All created files have exact content, and all verification commands include expected outcomes.

### Type and naming consistency

The skill directory, frontmatter name, agent prompt, README install path, and references all use `design-to-code`. The only allowed old name is the compatibility sentence explaining that `ky-design-to-html` was upgraded and renamed.
