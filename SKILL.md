---
name: jira-todo-fetcher
description: Fetch, display, and update Jira tasks
license: MIT
compatibility: opencode
metadata:
  language: python
  category: project-management
---

## What I do

I fetch, display, and update tasks from Jira. I provide:

- List of tasks with titles, descriptions, and direct links
- Single task view by index number
- Attachment download for specific or all tasks
- Clean text extraction from Jira's formatted descriptions
- Update task status to "En cours" or "Terminé"

## When to use me

Use this when you need to:

- Review pending tasks in your Jira project
- Get a quick overview of "To Do" and "En cours" items
- Download task attachments for offline work
- Transition tasks between statuses

## Setup

1. Create `.env` file in `scripts/` directory with credentials:

   ```env
   JIRA_EMAIL=your.email@example.com
   JIRA_API_TOKEN=your_api_token
   ```

## Usage

### Display tasks (default: TO_DO + EN_COURS)

```bash
python3 ./scripts/index.py
```

### Display a single task by index

```bash
python3 ./scripts/index.py 3
```

### Display all tasks (all statuses)

```bash
python3 ./scripts/index.py --show-all
```

### Download attachments for a specific task

```bash
python3 ./scripts/index.py --download-attachments 3
```

### Download all attachments

```bash
python3 ./scripts/index.py --download-attachments
```

### Update task status to EN_COURS

```bash
python3 ./scripts/index.py --update KAN-15 --status EN_COURS
```

### Update task status to TERMINE

```bash
python3 ./scripts/index.py --update KAN-15 --status TERMINE
```

## Notes

- Requires Jira API token from Atlassian account settings
- Default view shows tasks from "À faire" and "En cours" statuses
- Use `--show-all` to see tasks from all statuses including "Terminé"
- Status options for update: `EN_COURS` or `TERMINE`
- Attachments download to `scripts/downloads/` directory
- Tokens are stored locally in `.env` - never share this file
- Zero external dependencies (Python stdlib only)
