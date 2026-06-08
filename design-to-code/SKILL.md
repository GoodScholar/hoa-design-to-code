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
