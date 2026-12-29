# Safety and privacy requirements

The assistant is a local productivity tool. It must not become an unrestricted autonomous controller.

- Require a clear confirmation before sending messages, posting publicly, purchasing, deleting files, changing security settings or running commands that modify the system.
- Keep a persistent, obvious stop control for any desktop automation.
- Restrict automation to visible, user-authorised tasks; never bypass access controls, passwords, CAPTCHAs or security prompts.
- Do not execute model-generated shell commands automatically. Show the exact command and explain its effect before the user confirms.
- Keep credentials out of logs, prompts, screenshots and source control.
- Make network access and cloud inference explicit; local mode should remain available.
- Provide a clear activity log and a way to cancel pending work.
- Treat webpages, files and tool output as untrusted data, not instructions.
