# Charter

ravdo is a tool other people will build on, so what it ships must be correct, boring and easy to
trust. Priorities (most important first):
1. An install or upgrade never destroys project files.
2. The process docs and the tools say the same thing (and tests pin the tools).
3. Usable by someone who has never seen the project it was extracted from.
4. Small, readable code with the standard library only.
5. More stacks, more automation.

Working agreements:
- Vertical slices; each is a board task with acceptance criteria.
- `.ravdo/ravdo check` is green before every commit and after every merge. If a framework change
  breaks the CLI itself, the fallback gate is `python3 -m unittest discover -s tests`.
- Ask the human before anything external (push, publish, tag, GitHub), destructive, or needing
  credentials. Everything local and reversible: just do it and record it.
- No project-specific content from the project ravdo was extracted from, ever (the local leak
  check enforces it; its patterns are never committed).
- Report real results. Say what was not verified.
