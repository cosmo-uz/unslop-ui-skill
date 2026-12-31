# Unslop UI: a Claude skill

Finds what makes a page look AI-generated, removes it, and replaces it with choices that fit the product.

| Before | After |
|---|---|
| ![A laundry service page with a purple gradient headline, glow, pill badge and emoji cards](examples/before.png) | ![The same page rebuilt around a bank of lobby lockers, with the reader's locker in yellow](examples/after.png) |

Same product, same facts. The invented numbers are gone, and the locker in the lobby, which is what makes this service different, is now the page. Source: [before.html](examples/before.html), [after.html](examples/after.html).

## Install

**Any agent that supports skills**

```bash
npx skills add cosmo-uz/unslop-ui-skill
```

**Claude Code**

```
/plugin marketplace add cosmo-uz/unslop-ui-skill
/plugin install unslop-ui@unslop-ui-skill
```

Then ask in your own words:

> This landing page looks AI-generated. Fix it.

> Review src/components for slop, don't change anything yet

## How it works

Deleting a purple gradient is easy. The usual result is a cream page with a serif headline, which is the next default along. So the skill makes Claude decide before it edits:

1. **Learn** what the product is, who uses it and what is already decided. Your brand colours stay, even purple.
2. **Scan** the source for 30 known tells, and look at the rendered page.
3. **Decide** a direction from the product's own world, and write it down.
4. **Fix** in order: false claims, words, structure, type, colour, surfaces, motion.
5. **Keep it working:** handlers, forms, routes, analytics hooks, contrast, focus and phone layout.
6. **Check again**, including for the fashionable second kind of slop.

It never makes up numbers or quotes to replace the ones it removes. It lists what it needs from you instead.

## Use the scanner without Claude

Python 3.9 or newer, nothing to install. It reads HTML, CSS, SCSS, Less, JSX, TSX, Vue, Svelte and Astro, changes nothing and sends nothing.

```bash
cd skills/unslop-ui/scripts
python3 slopscan.py ../../../examples/before.html    # list tells with file and line
python3 slopscan.py src --json                       # for other tools
python3 slopscan.py src --fail-on 3                  # exit 1 at 3 or more different strong tells
python3 slopscan.py contrast "#6b7280" "#ffffff"     # WCAG contrast ratio
```

Did you mean it? Put a comment on the same line or the line above:

```html
<!-- slop-ok: side-stripe -->
```

The scanner matches patterns in source code. It can't tell whether a page is good, it knows Tailwind class names and common CSS but not every way to write a style, and its buzzword list is English only. A hit is a question to answer, not an error.

## What's inside

- [SKILL.md](skills/unslop-ui/SKILL.md): the workflow
- [tells.md](skills/unslop-ui/references/tells.md): each tell, why it reads as generated, and when to keep it
- [directions.md](skills/unslop-ui/references/directions.md): getting from a product to a design, with examples
- [slopscan.py](skills/unslop-ui/scripts/slopscan.py): the scanner

## Contributing

Found a false alarm or a new tell? [Open an issue](https://github.com/cosmo-uz/unslop-ui-skill/issues) with a snippet. Tests run with `python3 -m unittest discover tests`.

MIT license.
