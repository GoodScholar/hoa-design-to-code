---
name: design-to-code
description: Use when implementing or recreating a UI page, screen, route, component, dashboard, landing page, or empty state from a concrete visual reference such as a screenshot, Figma export, mockup, or existing UI image.
---

# Design to Code

## Core Rule

Do not jump directly from image to code.

Treat design recreation as an error-reduction loop:

1. Read the visual reference and produce a page map.
2. Split elements into code-rendered UI and external visual assets.
3. Decide the reference canvas, display viewport, and scaling strategy.
4. Detect whether the current workspace has a recognizable UI project target.
5. Choose the output track: project-native code or standalone preview.
6. Implement the page, route, component, or standalone preview.
7. Render in a real browser or run project-native verification.
8. Compare the result with the reference.
9. Correct specific visual errors and repeat when practical.

Keep analysis compact. Produce enough page-map and project-detection detail to guide implementation, but do not spend large token budgets describing obvious UI unless the user asks for a detailed teardown.

## Output Tracks

### Track A: Project-Native Code

Use this track by default when the current workspace is a recognizable project with a UI target.

Examples: React, Vue, Svelte, Angular, Astro, Next.js, Flutter, React Native, Expo, Taro, uni-app, and projects using an existing styling or component system.

This track should create or modify code inside the existing project structure. Prefer the project’s existing framework, routing conventions, styling conventions, component library, and asset locations.

### Track B: Standalone Preview

Use this track when the workspace is not recognizable, the user requests a standalone preview, detection fails without an explicitly named target, or project integration is unsafe.

This track keeps the original design-to-HTML workflow for browser previews, or the closest standalone preview format requested by the user.

## Inputs To Establish

Before implementation, infer or ask only when necessary:

- Visual reference: screenshot, mockup image, Figma export image, browser screenshot, or another concrete visual artifact.
- Reference canvas: use the image dimensions and aspect ratio when available; otherwise choose a reasonable desktop canvas and note it.
- Display viewport: the browser/window size used to preview the result.
- Output type: standalone preview, project page, route, component, partial component, or demo/preview route.
- Target project location: infer from the current project only when safe; ask when multiple apps, multiple routes, or ambiguous output locations exist.
- Asset availability: original logos, illustrations, product images, icons, screenshots, or only the reference image.
- Responsive scope: `pixel-preview` for one reference viewport or `production-responsive` for project breakpoints and narrow-screen checks.

Do not trigger this workflow for a page idea described only in prose. In that case, use normal frontend/product design judgment instead.

## Preflight Contract

Before writing code, produce this compact contract. If a required value is ambiguous, ask before editing project files:

```text
Reference: <source and canvas dimensions>
Target: <app/package and route, screen, or standalone output>
Output: <page | route | component | partial | preview | standalone>
Interaction scope: <static | demo-functional | production-integrated>
Data source: <fixture | existing API/hook | user-provided>
Responsive scope: <pixel-preview | production-responsive and target viewports>
Assets: <available | crop permitted | placeholder required>
Acceptance: <visual regions and checks to verify>
```

Never modify an existing production route when the user has not named it; use a preview route or ask for the target.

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

Before coding, inspect the workspace for project-native UI signals:

- `package.json` dependencies and scripts.
- `pubspec.yaml`, Flutter package structure, Android Gradle files, iOS project files, or platform-specific build manifests when present.
- Framework configs: `next.config.*`, `nuxt.config.*`, `vite.config.*`, `astro.config.*`, `angular.json`, `svelte.config.*`.
- App structure: `app/`, `pages/`, `src/pages/`, `src/routes/`, `src/app/`, `components/`.
- Styling signals: `tailwind.config.*`, `postcss.config.*`, `.module.css`, `.module.scss`, SCSS, styled-components, emotion, vanilla-extract.
- Component systems: shadcn/ui, MUI, Ant Design, Chakra UI, Radix UI, Headless UI, or project-specific component directories.
- Cross-platform UI systems: Flutter widgets, React Native/Expo, Taro, uni-app, or project-specific screen/component directories.

Read `references/framework-detection.md` for detailed detection rules.

If detection is clear, use Track A. If detection fails or the user requested a standalone preview, use Track B. A multi-target conflict is not detection failure: stop and ask, and do not silently fall back to standalone output.

Ask before writing when:

- Multiple framework signals conflict.
- The repository is a monorepo and the target app is unclear.
- The output route, page, or component location is unclear.
- Multiple styling systems exist and the target style convention is unclear.
- Multiple platform targets exist and the target app or package is unclear.
- The detected project has no safe screen, route, component, or preview location.

Do not reject a framework because it is not listed here. If the user names a framework, follow its local project conventions and use its native verification path.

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

For Track B, choose a standalone file or small static folder. Use semantic HTML/CSS for browser previews, or the requested standalone format for another target.

## Step 5: Set Canvas Fit

Before detailed styling, distinguish the reference canvas from the display viewport. Do not let a fixed-size mockup overflow, crop, float in a corner, or compress differently on either axis.

For browser previews, use the fixed-aspect-ratio stage or three-layer scaled canvas in `references/canvas-fit.md`. For production browser screens, preserve the reference breakpoint before adding responsive breakpoints. For native/cross-platform screens, record logical px versus bitmap px, device pixel ratio, system bars, `SafeArea`/safe-area insets, and platform breakpoints.

Always record the reference dimensions, target viewport(s), scaling strategy, and whether scrolling is intentional.

## Step 6: Build The Code

Implement the first pass as structure-first:

- Match page proportions and alignment before polishing details.
- Stabilize repeated UI units and asset slots before tuning details.
- Follow the repo's framework, navigation, component, styling, asset, naming, and file-layout conventions.

For Track A:

- Reuse compatible components and tokens; do not introduce a new framework, router, UI library, build tool, or package manager.
- Keep new code local to the target unless reuse is already required.
- Keep `static`, `demo-functional`, and `production-integrated` behavior distinct. Do not leave undeclared fake interactions.
- For `demo-functional` or `production-integrated`, write an interaction matrix listing trigger, state change, navigation target, and every close/back path, then verify each state.
- For demo-only behavior without an existing data contract, use deterministic local fixtures; do not add network, persistence, or fake loading.

For Track B:

- Keep the artifact self-contained except for required assets.
- Prefer the simplest native preview structure and preserve the declared canvas or device viewport.

Asset placeholders may protect layout in the first pass, but must be disclosed and must not add explanatory UI text absent from the reference.

### Accessibility

Preserve the target platform's semantic roles, accessible names, focus/navigation behavior, touch or click targets, and contrast. Visual fidelity does not justify replacing native accessibility primitives with decorative containers.

## Step 7: Render And Verify

Run `scripts/detect_project.py <workspace> --strict` and record its JSON result. Exit code `3` or any `conflicts` entry is a stop-and-ask condition unless the user named the target. Then run available project-native analysis, lint, tests, or build commands.

Render the target with its native surface: browser/dev server for Web; emulator, device, golden test, or screenshot tooling for native/cross-platform code. Treat all of these as platform-neutral rendered screenshots; browser previews may use `scripts/screenshot_page.py` and should write `verification.json`.

Capture the reference viewport and every declared target viewport; `production-responsive` includes a narrow viewport. Inspect the rendered image, because source review is not visual verification. Check full-canvas visibility, centering, clipping, aspect ratio, and unexpected empty space before component details.

Do not install missing verification tools without approval. If rendering cannot run, report exactly what was skipped and why.

## Step 8: Compare And Correct

Compare the rendered screenshot to the reference by region. Convert "doesn't look right" into concrete corrections:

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

- Output type: project-native code or standalone preview.
- Detected framework and styling system, or why no framework was used.
- Files created or modified.
- Which assets were used, missing, cropped, or represented by placeholders.
- What commands, viewport(s), screenshots, or manual checks were used for verification.
- Any remaining visual gaps or unverified assumptions.

Do not imply pixel-perfect fidelity unless screenshot comparison supports it.
