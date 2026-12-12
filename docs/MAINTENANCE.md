# Maintaining task documentation

Use Jira for task scope, status, dependencies, and scheduling. Use this directory for repository-specific material that helps someone implement, reproduce, or verify a Jira task.

## Where task docs go

- Put each task's files under `docs/tasks/<JIRA-KEY>/`, using the exact uppercase Jira key (for example, `KAN-16`). Keep related notes and small evidence files in the same directory.
- Use short, descriptive, lowercase, hyphen-separated Markdown filenames. Name the file for what it covers rather than repeating the Jira key in the filename.
- Start the main document with `# <Task title> (<JIRA-KEY>)` and link to the Jira issue near the top. Link to related repository files using paths relative to the document, and recheck those links when moving files.
- Follow the [KAN-16 baseline guide](<tasks/KAN-16/jetson-baseline.md>) for an example of how to organize setup, commands, and verification evidence.

## What to include

| Section | Contents |
| --- | --- |
| Context | What the task delivers, why it matters, and what's out of scope. |
| Acceptance criteria | Short, observable outcomes. Say how to verify each one, including any required hardware or environment. |
| Implementation or reproduction | Prerequisites, ordered steps, working directory, copyable commands, and expected output. Add this section when it helps someone repeat the work. |
| Verification | What actually ran, where it ran, what versions were tested, and what passed or remains pending. Keep development checks separate from target-hardware acceptance. |
| Source and planning | Cite the design review or other source when applicable. Use 1-based PDF page numbers. Link related Jira issues rather than copying their status. |

For roadmap-derived dates, write `Target window: YYYY-MM` (or a month range). If Jira uses Start date and Due date to show the full window, treat those dates as timeline boundaries, not committed day-level deadlines. Refine them in Jira as work is scheduled.
