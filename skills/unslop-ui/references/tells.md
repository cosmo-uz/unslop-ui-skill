# The tells

Each entry gives the tell, why it reads as generated, what to do, and when to leave it. Names in `code` are scanner rule ids. Entries marked *by eye* can't be found by the scanner.

One tell proves nothing. Five on one screen mean nobody was choosing.

## Contents

1. [Truth and copy](#truth-and-copy)
2. [Layout](#layout)
3. [Colour](#colour)
4. [Type](#type)
5. [Decoration](#decoration)
6. [Motion](#motion)
7. [Craft](#craft)
8. [Second-wave slop](#second-wave-slop)

## Truth and copy

**Invented proof** (`invented-proof`). "10,000+ happy users", "99.9% uptime", "Trusted by", five-star quotes from Sarah Chen. Visitors have learned to discount these, and if they are made up they are a false claim. Use facts the project can back up, or cut the section. *Keep* when the number or quote is real; ask if you can't tell.

**Buzzwords** (`buzzwords`). Elevate, seamless, supercharge, unlock, effortless, empower, next-generation. They fit any product, so they describe none. Replace with what happens: "Supercharge your workflow" becomes "Import a bank statement and get a filled-in tax form".

**The contrast formula** (`not-just`). "Not just a calendar. A new way to work." Say the second half, concretely, or say nothing.

**Generic buttons** (`generic-cta`). "Get started" beside "Learn more". Name the action and give the page one main one. *Keep* "Get started" when it really starts a setup flow.

**Filler text** (`lorem`). Lorem ipsum hides layout problems. Use realistic content at realistic length, including the longest name and the empty case.

**Headline plus subtitle that says the same thing** (*by eye*). Every section has a title, then a grey sentence rewording it. Delete the sentence unless it adds a fact.

## Layout

**Icon card row** (`icon-tile`, `three-up`). Three or six equal cards, each with an icon in a tinted rounded square, two-word title, two-line blurb. It gives everything the same importance, which means the author did not know what mattered. Lead with the strongest point at full size, show it instead of describing it, and put the rest in a plain list. *Keep* for real peers people choose between, such as plans or categories.

**Pill above the headline** (`hero-pill`). A small rounded badge, often with a sparkle or a pulsing dot: "Now in beta", "AI-powered". It takes the best spot on the page for the least useful words. Remove it. *Keep* for real news with a link.

**The standard page order** (*by eye*). Hero, logo strip, three features, how it works in three steps, testimonials, pricing, FAQ, big gradient call to action, four-column footer. Nobody needs all of it. Order the page by the questions a visitor has, and stop when they are answered.

**Everything centred** (`all-centred`). Centred paragraphs have ragged starts and flatten hierarchy. Align text left; centre short, isolated moments.

**Coloured side stripe** (`side-stripe`). A card with a thick coloured left border. Usually there to make a box look less plain. *Keep* for a real status or quote, where the colour is a code the user knows.

**Cards inside cards** (*by eye*). Boxes used where space or a rule would do. Keep the outermost container that means something.

**Four stat tiles on a dashboard** (*by eye*). Total users, revenue, active now, growth, each with a green percentage. Ask which number makes someone act, make that one large, and give it context: a target, a trend, what is normal.

## Colour

**Purple to blue gradient** (`purple-gradient`, `indigo-default`). The best-known tell, inherited from a framework's demo colour. Take colour from the product's world. *Keep* if it is the brand.

**Gradient text** (`gradient-text`). Weakens the most important words on the page and often fails contrast. Use solid ink; get emphasis from size or weight.

**Glow blobs** (`glow-blob`). Large blurred circles behind the hero. They add atmosphere about nothing. Remove them, or put the actual product there.

**Colour on everything** (*by eye*). A different pastel per card, coloured icons, coloured labels. If colour is everywhere it can't point at anything.

## Type

**Default face** (`default-font`). Inter, Geist, Space Grotesk, Poppins, or Instrument Serif for flavour. They are good faces; the problem is arriving at them without looking. Choose for the content: does it have many figures, long reading, small labels, a script beyond Latin? Check the font covers the languages used. The system font is an honest choice for tools. *Keep* when the design system specifies it.

**Tracked uppercase labels** (`micro-label`). A tiny wide-spaced capital line over every heading: FEATURES, HOW IT WORKS. The heading already does that job. Remove them; if a category matters, set it at a readable size.

**Italic accent word** (`accent-word`). One headline word in italic serif or another colour. Now as common as the gradient. Write a headline that doesn't need it.

**Timid scale** (*by eye*). 14, 16, 18, 20, 24: nothing leads. Use fewer sizes with bigger jumps.

**Tiny grey text** (`tiny-text`). Type under 12px, in light grey. Reads as elegant in a mock-up and as unreadable on a phone.

## Decoration

**Emoji as icons** (`emoji-icon`). They change with the platform, ignore your colours and clash with each other. Use one icon set, or none; most labels don't need a picture. *Keep* in chat, reactions and content users wrote.

**Sparkles** (`sparkle`). Shorthand for "AI". Say what the feature does.

**Frosted glass** (`glass`). Blur over a flat background blurs nothing. *Keep* where content really scrolls beneath, such as a sticky header.

**Fake window** (`fake-window`). Three traffic-light dots around a made-up terminal or browser. Show the real interface, cropped to the interesting part.

**Same big radius everywhere** (`big-radius`). Buttons, cards, inputs and images all at 16px or more, plus a soft shadow. Tie radius to role and size: an inner radius is smaller than the outer one, and full-bleed things have none.

## Motion

**Lift on hover** (`hover-lift`). Cards rise and grow, including ones that aren't clickable. Movement promises an action. Limit it to things that do something, and prefer a change of colour or underline.

**Reveal on scroll** (`scroll-reveal`). Every section fades up. It delays reading and can leave blank areas if the script fails. Let content be there.

**Pulsing dot** (`pulse-dot`). Suggests something live. *Keep* if something is.

**`transition: all`** (`transition-all`). Animates properties nobody meant to. List them.

## Craft

**Dead links** (`dead-link`). `href="#"` in navigation and footers for pages that don't exist. Link them or remove them.

**Removed focus ring** (`no-focus`). `outline: none` with nothing in its place locks out keyboard users. Style `:focus-visible`.

**Only the happy state** (*by eye*). No empty list, no loading, no error, no long name. Generated screens show perfect data; real ones rarely have it.

## Second-wave slop

What tends to appear after someone says "make it look less AI". Reaching for these without a reason is the same mistake.

- **Warm editorial** (`cream-editorial`). Cream ground, high-contrast serif, terracotta or rust accent. Right for some bakeries, wrong for a payroll tool.
- **Terminal chic.** Near-black ground, one acid green or orange accent, monospace everywhere.
- **Hairline grid.** One-pixel rules, numbered sections (01, 02, 03), monospace metadata, fake coordinates and version numbers.
- **Neo-brutalist kit.** Thick black borders, hard offset shadows, yellow and pink.
- **Blank minimalism.** Everything removed, nothing decided. Tidy, and just as anonymous.

Any of these can be right. The test is whether the subject led there.
