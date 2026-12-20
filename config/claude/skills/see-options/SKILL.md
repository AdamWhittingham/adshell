---
name: see-options
description: Build several versions of a visual or UI change behind a temporary switch, show the user a screenshot of each, and clean up after they choose. Use when the user asks to "see options", "show me some designs", "prototype 3 layouts", "what would option 2 look like", "try both and show me", or otherwise wants to compare looks before deciding. Not for a single change the user has already described exactly.
---

# see-options

The user decides by looking, so the screenshots are the deliverable. Nothing is committed until they choose.

## 1. Decide what varies

- Default to three options plus the current design, unless the user gave a number.
- Make the options different in one or two clear ways (layout, colour, density), not small variations of each other. Keep to the project's existing colours and components unless the user asked for new ones.
- Do not ask about things a sensible default covers. Ask only if the request could mean two very different things.

## 2. Put each option behind one switch

- Use the simplest switch the project allows: a query parameter (`?option=2`), an environment variable, or a hidden setting. Use one switch for all the options, and keep the current design as option `0`.
- Mark every piece of option code with the comment `OPTION-SWITCH: <short name>` so that you can find all of it later with one `grep`.
- Keep option code apart from the code that stays (separate CSS classes, components or functions), so that removing the losers is a small diff.

## 3. Run your own copy

- Do not touch the user's running dev server, its port or their live data. Start a copy on another port with a copy of the data.
- Use the project's own `make dev` (or equivalent) with a port override where possible.

## 4. Take the screenshots

- Use the built-in browser (or the app's own window for Electron or native apps). Take every option at the same viewport size and in the same state (same data, same item selected, same scroll position), so that only the design differs.
- If the change affects more than one state (empty, busy, error, dark mode, a narrow window), take each option in the most telling state and say which one you chose.
- Save the images in the scratchpad and send them with `SendUserFile`, named and captioned to match the option numbers.

## 5. Ask for a choice

Number the options to match the screenshots, and give each one a one-line trade-off. The user often replies by number, and may combine options ("2, with the chips from 3"). Build a combination as a new option and screenshot it before you clean up.

## 6. Clean up after the choice

1. Make the chosen option the only behaviour. Remove the other options and the switch, unless the user asks to keep them. If they want to keep more than one, turn the switch into a real, named setting with a proper control and default.
2. `grep -rn "OPTION-SWITCH"` must find nothing (unless the user kept the options as a setting).
3. Run the tests, take one screenshot of the final result, and stop your dev server copy.
4. Commit the chosen design by explicit path with a message that names what was chosen.
