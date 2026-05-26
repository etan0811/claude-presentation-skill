# HTML Skeleton

The canonical template for all generated presentations. Replace `{{PLACEHOLDERS}}` with actual values.

```html
<!DOCTYPE html>
<html lang="en" data-theme="{{THEME}}"{{VARIANT_ATTR}}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{TITLE}}</title>

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/reveal.js/5.2.1/reveal.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/reveal.js/5.2.1/theme/black.min.css">

<link rel="stylesheet" href="fonts/font-stacks.css">
<link rel="stylesheet" href="themes/variables.css">
<link rel="stylesheet" href="themes/{{THEME_FILE}}">
<link rel="stylesheet" href="base/layouts.css">
<link rel="stylesheet" href="base/components.css">
<link rel="stylesheet" href="edit-mode.css">

{{CUSTOM_STYLES}}
</head>
<body>

<div class="reveal">
<div class="slides">

{{SLIDES}}

</div><!-- /.slides -->
</div><!-- /.reveal -->

<script src="https://cdnjs.cloudflare.com/ajax/libs/reveal.js/5.2.1/reveal.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/reveal.js/5.2.1/plugin/notes/notes.min.js"></script>
<script src="base/edit-mode.js"></script>
<script src="base/reveal-config.js"></script>
<script>initReveal();</script>

</body>
</html>
```

## Placeholder reference

| Placeholder | Value |
|---|---|
| `{{THEME}}` | `dark-tech` or `brand-grindr` |
| `{{VARIANT_ATTR}}` | Empty for dark-tech. ` data-variant="allhands"` (or `board`, `board-dark`) for brand-grindr. |
| `{{TITLE}}` | Presentation title |
| `{{THEME_FILE}}` | `dark-tech.css` or `brand-grindr.css` |
| `{{CUSTOM_STYLES}}` | Optional `<style>` block for accent color overrides. Omit if using default palette. |
| `{{SLIDES}}` | All `<section>` elements |

## Custom styles example

When the topic calls for a non-default palette:

```html
<style>
:root {
    --accent-1: #f59e0b;
    --accent-4: #ff7043;
    --blue: #f59e0b;
    --coral: #ff7043;
}
</style>
```

## Background gradient patterns

Vary per slide. Examples for dark-tech:

```
radial-gradient(ellipse at 30% 60%, rgba(66,165,245,0.15) 0%, #0a0e27 55%, #060918 100%)
linear-gradient(160deg, #0a0e27 0%, #1a1040 50%, #0d1230 100%)
radial-gradient(ellipse at 70% 30%, rgba(38,198,218,0.12) 0%, #0a0e27 60%)
radial-gradient(ellipse at 50% 80%, rgba(102,187,106,0.1) 0%, #0a0e27 55%)
linear-gradient(135deg, #0a0e27 0%, #1a0a2e 50%, #0a0e27 100%)
```

For brand-grindr, replace navy base (`#0a0e27`) with black (`#000000`) and use amber tints:

```
radial-gradient(ellipse at 30% 60%, rgba(255,200,0,0.08) 0%, #000000 55%)
linear-gradient(160deg, #000000 0%, #1A1A00 50%, #000000 100%)
```

For board variant, omit `data-background-gradient` entirely — the CSS forces flat white.
