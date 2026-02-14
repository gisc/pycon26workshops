# Facilitator Notes - 01 PyFun: Rhythm + Debate

## Overview
- Goal: introduce variables, lists, loops, conditionals, functions through a playful rhythm generator and a short design debate.
- Audience: beginners and early intermediates.
- Outcome: students can decompose a problem, write simple functions, and justify their design choices using program output.

## Agenda (90-120 min)
- Warm-up (10): favorite song or debate topic; set goals.
- Variables + Output (10): change `tempo`, rerun, discuss output length and stability.
- Lists + Loops (20): build measures via `make_measure`; connect beats to list elements.
- Conditionals (15): accent logic with `accent_every_n`; explain modulo and `enumerate(start=1)`.
- Functions + Composition (20): define `verse()` and `chorus()`; discuss decomposition and reuse.
- Debate (15-20): pairs present claim-reason-evidence; peer rebuttal; refine code.
- Share-out (10): quick demos; reflect and next steps.

## Prompts
- How does increasing `tempo` change your output? What stays the same?
- Where would a function help you avoid repeating code?
- What's your evidence that your design is clearer? Show program output.

## Pitfalls and Support
- Index errors: use `enumerate(measure, start=1)` for accent positions.
- Pattern length vs. measure length: demonstrate modulo (`i % len(pattern)`).
- Overlays: clarify combination logic; avoid double-rest collisions.

## Extensions
- User input: prompt for `tempo` or `accent_every` via `input()` and `int()`.
- Bridge section: add a `bridge()` function with a new pattern.
- Visuals: swap symbols for emojis to aid accessibility.

## Materials
- Starter script: `workshops/01pyfun/starter.py`
- Handout templates (optional to print or copy):
  - Rhythm Grid: beats 1..N with symbol blanks
  - Claim-Reason-Evidence: structured justification
- Reflection 3-2-1: learning, questions, improvement

## Setup
- Ensure Python runs (`print("hello")` test) or use a browser IDE.
- Distribute the starter script to reduce typing overhead.
- Encourage narration before coding; enforce small, testable changes.

## Assessment
- Observe whether students can:
  - Modify variables and explain effects.
  - Build measures and accent patterns without errors.
  - Write and call their own functions.
- Present claim-reason-evidence grounded in output.

## Accessibility
- Use readable symbols or emojis; adjust tempo to manageable lengths.
- Pair work with clear turn-taking; provide printed grids.

## Risks & Mitigation
- Stuck on syntax: provide a mini "cheat strip" and working examples.
- Overlong debates: timebox and require code-backed evidence.
- Varying speeds: advanced prompts (bridge/input) for fast finishers.