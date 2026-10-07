# Professor Meetings and Feedback

This directory stores useful material related to weekly professor meetings, but it is **not intended to be a complete record of all valuable research information**.

A meeting note can be incomplete, informal, or focused only on a few issues. Important ideas may instead emerge later during daytime discussion, literature review, experiment analysis, or independent reflection.

## Flexible organization

For a simple meeting, use one file:

`YYYY-MM-DD_notes.md`

If useful, add separate files:

`YYYY-MM-DD_followup.md` — later interpretation, decisions, or questions  
`YYYY-MM-DD_actions.md` — concrete tasks extracted from the meeting

If there are several artifacts, create a dated directory:

```
YYYY-MM-DD/
  notes.md
  followup.md
  slides.pdf
  figure.png
  ...
```

Do not create these files or folders unless they are useful.

## What to preserve
When possible, distinguish:
- what was actually said or shown,
- what the user/GPT later inferred from it,
- what was accepted as a research direction,
- what still needs evidence or clarification.

There is no required template. Useful headings may include:
- Raw notes
- Critiques / concerns
- New ideas
- Possible direction changes
- Action items
- Questions to clarify
- Follow-up interpretation

## How meeting material affects the project
- Meeting feedback is important but not automatically authoritative.
- Do not promote suggestions directly to `RESEARCH_CONTEXT.md`.
- During later daytime discussion, decide what should become a confirmed decision, an open question, an experiment, or simply historical context.
- A major meeting change should trigger a comparison against existing evidence rather than immediate deletion of prior work.
- Only meeting files linked from `10_workspace/CURRENT.md` need to be read by the next nightly run.
