# Software Engineering Skill

Use this skill for maintainable software changes.

## Workflow
1. Inspect the current architecture and reproduce the issue.
2. Define the smallest testable change.
3. Keep modules focused and APIs typed.
4. Validate inputs at trust boundaries.
5. Add tests for expected behaviour and failure cases.
6. Run formatting, static checks and tests.
7. Explain changed files, setup steps, limitations and rollback.

## Engineering rules
- Never execute model-generated shell commands or Python.
- Never log credentials, tokens or private user content.
- Require explicit approval before sending messages, deleting data, publishing, installing software or changing system settings.
- Prefer local-first operation and least privilege.
