# Framework Detection

Use this reference before generating project-integrated UI code for Web, native, or cross-platform targets.

## Core Principle

Do not identify a framework from one signal alone when writing into an existing project. The frameworks below are detection examples, not an allowlist.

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
- `pubspec.yaml`, `app.json`, `app.config.*`, `project.config.json`, platform manifests, and build files
- lockfiles: `package-lock.json`, `npm-shrinkwrap.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lockb`, `bun.lock`
- framework configs
- top-level app directories
- nearby source files in the intended target area

Do not install dependencies or run package manager commands just to detect a framework.

Run `scripts/detect_project.py <workspace> --strict` when available. Exit code `3` and any `conflicts` entry require confirmation; an explicitly named user target may override an incomplete detector result. Use each app's `evidence` map when explaining why it was detected.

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

## Flutter

Strong signals:

- `pubspec.yaml` declares the Flutter SDK.
- `lib/main.dart`, `lib/`, `test/`, or Flutter platform folders are present.
- Existing widgets, routes, themes, localization, state-management, and feature directories establish local conventions.

Output preference:

- Follow the existing screen/page, widget, routing, theme, and state-management structure.
- Reuse project widgets and design tokens before creating local replacements.
- Place assets according to `pubspec.yaml` and existing asset conventions.
- Verify with existing `flutter analyze`, tests, golden tests, builds, emulator/device screenshots, or project scripts.

## React Native And Expo

Strong signals:

- `react-native` or `expo` appears in `package.json`.
- `app.json`, `app.config.*`, `metro.config.*`, `ios/`, or `android/` is present.
- Existing screen, navigation, component, theme, and platform-specific file conventions are visible.

Output preference:

- Follow the existing navigation, safe-area, styling, theme, and platform file conventions.
- Reuse existing native components and accessibility primitives.
- Verify with project scripts and an available simulator/device or screenshot test.

## Taro, uni-app, And Mini Programs

Strong signals:

- `@tarojs/taro`, `@dcloudio/uni-app`, framework configs, `project.config.json`, `pages.json`, or mini-program manifests are present.
- Existing page registration, component, style-unit, and platform adapter conventions are visible.

Output preference:

- Follow the project's React/Vue syntax and target-platform component restrictions.
- Update page registration only when the target path is explicit.
- Use the existing build and preview commands; do not assume browser rendering is authoritative.

## Other UI Frameworks

An explicitly named target is valid even when it is not listed above. Inspect its manifests, source structure, nearby components, routing/navigation, styling, asset, accessibility, and verification conventions. Ask only when the target location or competing project signals remain ambiguous.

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
- Multiple platform targets exist and the intended target is unclear.

Report conflicts like this:

```text
I found multiple possible frontend targets:
- Next.js: evidence ...
- Vite React: evidence ...
Which target should receive the generated design implementation?
```

## Detection Failure

If no safe project-native UI target is found:

1. State which signals were checked.
2. Explain that project-integrated output is unsafe.
3. Use the explicitly named target framework when the user supplied one; otherwise fall back to a standalone preview or ask for the target.
