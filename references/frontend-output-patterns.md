# UI Output Patterns

Use this reference after project detection and before writing project-integrated UI code.

## Core Principle

Generate the smallest project-native output that satisfies the request.

Prefer, in order:

1. Existing target file when the user selected or named one.
2. Existing route/page convention when the design is a full screen.
3. Existing component convention when the design is a reusable section.
4. A demo or preview route when visual review is needed but the production destination is unclear.
5. A standalone preview when project integration is unsafe.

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

## Flutter

- Follow the existing `lib/` feature, screen, widget, routing, theme, and state-management conventions.
- Use Flutter asset declarations and existing design tokens.
- Verify with `flutter analyze`, tests, golden tests, builds, or emulator/device screenshots when available.

## React Native / Expo

- Follow existing screen, navigation, safe-area, theme, platform-file, and native component conventions.
- Preserve accessibility props and platform-specific behavior.
- For tabs and modals, define selected state, open/close paths, system-back behavior, and real navigation versus local state. Use the project's modal semantics, including `onRequestClose` where applicable, and avoid applying safe-area insets twice.
- Verify with project scripts and an available simulator/device or screenshot test.

## Taro / uni-app / Mini Programs

- Follow existing page registration, component syntax, style units, platform adapters, and manifest conventions.
- Modify page registration only when the target path is explicit.
- Use the project's native build and preview commands for verification.

## Other UI Frameworks

When the user names a framework not listed here, inspect its local source, manifest, navigation, styling, asset, accessibility, and verification conventions. The list is illustrative, not restrictive.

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

1. Project-native analysis or typecheck when available.
2. Lint or format validation when available.
3. Unit/component tests when relevant and existing.
4. Build when not too expensive.
5. Dev server plus browser screenshot, or emulator/device/golden screenshot for non-browser targets, when practical.

Report any skipped verification and the reason.
