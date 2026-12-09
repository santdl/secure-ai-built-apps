# Contributing

Corrections and field experience are welcome, especially from people who
operate small environments and have found a control here to be wrong,
missing or impractical.

## What helps most

- A checklist item that produced a false sense of safety, with what it missed.
- A control that could not be met in practice, and what you did instead.
- A mapping to a framework that is inaccurate or out of date.
- A defect in the reference application.

## How

1. Open an issue describing the problem before a large change.
2. Keep pull requests focused on one topic.
3. For changes to `reference/`, run `ruff check .`, `ruff format --check .`
   and `pytest` and make sure CI passes.
4. When adding or changing a control or checklist item, keep the identifier
   scheme (`ENV-nn`, `SEC-nn`, and so on) and update
   `docs/05-framework-mapping.md`. Do not renumber existing items.

## What does not belong here

- Real company data, hostnames, credentials or screenshots of real systems,
  even as examples.
- Product recommendations without a stated reason.

By contributing you agree that your contribution is licensed under the same
terms as the part of the repository it changes (see `LICENSE` and
`LICENSE-docs.md`).
