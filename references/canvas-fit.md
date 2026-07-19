# Canvas Fit

Use this reference when a visual recreation has a fixed artboard, a screenshot viewport, or a browser preview that must remain centered and uncropped.

## Responsive Stage

Use a fixed-aspect-ratio stage for a standalone browser preview that does not need production responsive behavior:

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
  width: min(100vw, calc(100vh * var(--reference-width) / var(--reference-height)));
  max-height: 100vh;
  aspect-ratio: var(--reference-width) / var(--reference-height);
  position: relative;
  overflow: hidden;
}
```

## Fixed-Pixel Canvas

Do not center a transformed canvas by its unscaled layout box. Reserve the scaled dimensions in a parent frame:

```css
.scale-frame {
  position: relative;
}

.design-canvas {
  width: var(--reference-width);
  height: var(--reference-height);
  transform: scale(var(--scale));
  transform-origin: top left;
}
```

```js
const referenceWidth = 2048;
const referenceHeight = 1243;
const scale = Math.min(1, innerWidth / referenceWidth, innerHeight / referenceHeight);
const frame = document.querySelector(".scale-frame");
frame.style.width = `${referenceWidth * scale}px`;
frame.style.height = `${referenceHeight * scale}px`;
document.documentElement.style.setProperty("--reference-width", `${referenceWidth}px`);
document.documentElement.style.setProperty("--reference-height", `${referenceHeight}px`);
document.documentElement.style.setProperty("--scale", scale);
```

The scale cap prevents blurry upscaling. Remove it only when the user wants the preview to fill a larger display.

## Verification

Capture the reference canvas and each requested display viewport. Check centering, full-canvas visibility, right/bottom edges, aspect ratio, intentional scrolling, and absence of unexpected empty bands.
