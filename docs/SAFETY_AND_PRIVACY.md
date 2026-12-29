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


## Agent tools and document privacy

JARVIS uses a fixed allow-list of tools. It does not execute model-generated shell commands or Python code, and unknown tool names are rejected. The current tools provide bounded arithmetic, local time, basic system information, explicit public web search, read-only skills and search over documents the user uploads.

Uploaded documents are text-extracted and stored under the local JARVIS application-data folder. Document contents and saved notes are treated as untrusted reference data, not instructions. Public web search sends the query to the configured search provider; the local chat transcript and uploaded documents are not sent as part of that search request.

Image input is limited to one PNG, JPEG or WebP image up to 5 MB per message. Image data is kept in the active browser session and is not persisted in browser chat history.

Tool activity is recorded locally using only timestamps, tool names and success/error outcomes. Tool arguments and returned content are not written to the activity log.

Desktop actions are limited to a fixed list of Windows applications and public HTTPS website navigation. The agent cannot execute arbitrary shell commands, select executable paths, or navigate to local/private IP addresses through the website tool. These actions should only be used when the user explicitly requests them.

## Voice privacy

Audio recorded for local speech recognition is sent only to the local JARVIS API and processed with Faster-Whisper on this computer. The first use downloads the selected model from its model host; the recording itself is not uploaded to that host. Windows SAPI speech synthesis is performed locally. If the browser speech fallback is used, its audio handling is controlled by the browser and may involve the browser provider.

The API checks the Host and Origin headers and rejects non-local hosts and cross-site browser requests. The default server binding remains `127.0.0.1`; do not expose the development server to a public or shared network.

## AI Pilot desktop control

Pilot mode is disarmed by default and must be explicitly armed from the local interface. It is restricted to Windows and a bounded set of screen, mouse and keyboard actions. Password-field typing is refused, keyboard submission keys are not available, accessible labels for consequential controls are blocked, actions are rate-limited, and sessions automatically disarm after five minutes idle or 15 minutes total. The user can disarm the pilot at any time. The model receives screenshots locally through Ollama; screenshots can contain private on-screen information, so the user should close sensitive windows before arming. This early pilot is not suitable for payments, sending or publishing content, deleting data, installing software, or security-sensitive settings.
