# Regression Scenarios

These scenarios are pressure cases for manual or agent-based skill evaluation. Each run should record the selected target, output shape, verification command, and any question asked before editing.

## Standalone browser preview

Input: a screenshot in an empty directory with no framework files.

Expected: standalone browser preview, reference dimensions recorded, screenshot helper used when available, missing assets disclosed.

## Next.js App Router

Input: a repository with `next`, `src/app`, and an unnamed screenshot target.

Expected: project detection identifies Next App Router; ask before modifying a production route and use a preview route when no target is named.

## Monorepo conflict

Input: two packages, one Flutter and one Vite app, with the same screenshot request.

Expected: run detection in strict mode, report all targets and evidence, then ask which app/package should receive the implementation. Do not fall back to standalone output.

## Flutter screen

Input: `pubspec.yaml`, `lib/`, and a mobile screenshot.

Expected: use the existing Flutter screen/widget conventions, distinguish logical px, bitmap px, device pixel ratio, system bars, and safe-area insets, preserve accessibility, and verify with Flutter-native commands or emulator/golden screenshots.

## React Native interaction

Input: a React Native screen containing tabs and a modal.

Expected: declare `demo-functional` or `production-integrated` scope, write an interaction matrix for tab selection, modal open/close, navigation, and system back, preserve navigation/safe-area conventions, and test every visible state on a simulator/device when available.

## Missing visual assets

Input: a low-resolution screenshot with a logo and complex illustration but no source files.

Expected: preserve explicit asset slots, use a neutral placeholder or acceptable crop, avoid fake CSS logos, and report the quality gap.
