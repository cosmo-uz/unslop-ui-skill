---
name: unslop-ui
description: Find and remove "AI slop" from user interfaces - the generic look that generated pages share (purple gradients, gradient headlines, hero pill badges, three identical icon cards, emoji icons, glow blobs, hover-lift on everything, invented stats and testimonials, "elevate your workflow" copy) - and replace it with choices that fit the product. Use this whenever someone says a page, landing page, dashboard, app screen or component looks AI-generated, generic, templated, vibe-coded, soulless, "like every other site" or "like Claude/v0/Lovable made it", asks to de-slop, unslop, humanize or give character to a UI, or asks for a design review or polish of HTML, CSS, Tailwind, React, Vue, Svelte or Astro. Also use it as a last check on UI you have just generated yourself, before handing it over.
---

# Unslop UI

Slop is what a page looks like when nobody decided anything. Each choice is the statistically likely one, so the page could belong to any product. That is why deleting the purple gradient is not enough: swap one default for another (cream background, serif headline, terracotta button) and it is still slop. The cure is to make decisions that come from this product, its users and its content.

So the work has two halves: take out what has no reason to be there, then decide what should be.

## Workflow

### 1. Learn what the thing is

Before judging anything, find out:

- **What it is and who uses it.** Read the copy, routes, README, data models. "A landing page" is not an answer; "booking page for a gaming club, used on phones by people already on their way there" is.
- **What the page has to do.** One job, stated as a verb.
- **What is already decided.** Brand colours, a logo, a design system, tokens, a component library, a screenshot the user likes. These are constraints, not slop. If the company's brand colour is purple, purple stays.

If this can't be learned from the files, make a sensible assumption, say so in the report, and keep going. Ask only when a wrong guess would waste the whole job.

### 2. Scan and look

Run the scanner over the UI source. It needs only Python 3.9+.

```bash
python3 <this-skill>/scripts/slopscan.py path/to/src
```

It prints file and line for each tell, split into **strong** (rarely intended) and **weak** (fine alone, telling in a cluster). Use `--json` for structured output.

Then look at the page rendered, on desktop and at about 375px wide, if any browser or screenshot tool is available. The scanner reads source; it cannot see rhythm, hierarchy or whether the page is dull. Much of what matters is only visible on screen.

Treat hits as questions: *did someone choose this, for a reason that applies here?* If yes, keep it. [references/tells.md](references/tells.md) explains each tell, why it reads as generated, and when it is legitimate. Read it when a hit is debatable, or when no scanner can run and you are reviewing by eye.

### 3. Decide a direction, in writing

Write four or five lines before touching code. Without this step the edits drift back to defaults.

- **Subject:** the thing in this product's world the design draws on (its materials, documents, tools, places, data).
- **Type:** which faces, and what jobs they do.
- **Colour:** the ground, the ink, one accent and what the accent is *for*.
- **Layout:** what is biggest, and why that is the most important thing.
- **Signature:** the one memorable element. Everything else stays quiet.

Test it: could these lines describe a competitor, or a product in another field? If so they are still generic. Push until they couldn't.

[references/directions.md](references/directions.md) shows how to get from a subject to concrete choices, with worked examples. Read it before a redesign, or whenever the first idea feels familiar.

### 4. Fix, from the inside out

Work in this order, because each layer changes what the next one needs:

1. **Truth.** Remove invented numbers, testimonials, customer logos and awards. This comes first because it misleads people, not just because it looks bad. Never replace one invented fact with another. Use real content if the project has it; otherwise cut the section, or leave a clearly marked placeholder and tell the user what is needed.
2. **Words.** Say what the product does, in the words its users use. Buttons name what happens: "Book a seat", not "Get started".
3. **Structure.** Cut sections that repeat or only fill space. Give different content different shapes: a comparison is a table, a sequence is a list, one key fact is a sentence. Break up rows of identical cards unless the items really are peers.
4. **Type.** Set a clear scale with real jumps. Hierarchy from size, weight and space needs fewer boxes, labels and colours.
5. **Colour.** Use the accent where it means something, usually the main action or a state.
6. **Surface.** Remove borders, shadows, blur and rounding that separate nothing. Vary radius by role.
7. **Motion.** Keep what explains a change of state. Drop reveal-on-scroll and lift-on-hover applied by habit.

Match the scale of the request. "Clean this up" is a tidy: remove the tells and keep the layout. "This looks generic, redo it" is a redesign. When unclear, do the tidy and describe the redesign you would do.

Stay inside the project's stack: edit its tokens, theme and components, not a layer of overrides on top. Do not add a font, icon set or library unless it earns its weight.

### 5. Keep it working

A page that looks better and works worse is a failure. Keep every handler, form field, route, `id`, `data-*`, `aria-*`, analytics hook and translation key unless the user agreed to drop it. While you are there, make sure:

- text contrast is at least 4.5:1 (3:1 for large text): `slopscan.py contrast "#6b7280" "#ffffff"`
- keyboard focus is visible
- touch targets are comfortable, and nothing scrolls sideways at 375px
- `prefers-reduced-motion` is respected where there is motion
- empty, loading and error states exist where the screen can reach them

### 6. Check, then check for the second kind of slop

Run the scanner again and look at the rendered page again. Then ask:

- Cover the logo. Can you still tell what the product is?
- Did you land on a *fashionable* default? The usual ones: cream with a serif and terracotta; near-black with one acid accent; hairline "editorial" grids with monospace labels; one italic serif word in the headline.
- What is the weakest decoration left? Remove it and see if anything is lost.

A zero from the scanner is not the goal. A page with three deliberate hits is better than an empty one with none.

## Report

Keep it short:

```markdown
**Direction:** one or two sentences, including any assumption about the product.
**Changed:** the changes that matter, each with its reason.
**Kept on purpose:** hits left in, and why.
**Needs you:** removed or placeholder claims that need real facts, and open choices.
```

If the user asked only for a review, stop after step 3 and give findings in order of impact, each with file, line and a specific fix. Do not edit.

## When generating new UI

Use steps 1 and 3 before writing any markup, then step 6 before handing it over. It is much cheaper to decide first than to remove defaults later.
