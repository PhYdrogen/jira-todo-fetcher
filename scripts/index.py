import os
import sys
import argparse
from jira_fetcher import JiraTodoFetcher, load_dotenv


def main():
    env = load_dotenv()

    email = env.get("JIRA_EMAIL", "fossecruor@gmail.com")
    api_token = env.get("JIRA_API_TOKEN", "")

    if not api_token:
        print("Error: JIRA_API_TOKEN not found in .env file")
        sys.exit(1)

    fetcher = JiraTodoFetcher(email, api_token)

    parser = argparse.ArgumentParser(description="Jira Task Fetcher")
    parser.add_argument("--update", metavar="KEY", help="Update task status by issue key")
    parser.add_argument("--status", choices=["EN_COURS", "TERMINE", "A_CHECK"], help="New status for --update")
    parser.add_argument("--show-all", action="store_true", help="Show tasks from all statuses")
    parser.add_argument("--download-attachments", action="store_true", help="Download attachments")
    parser.add_argument("--create", action="store_true", help="Create a new task (requires --title)")
    parser.add_argument("--title", metavar="TITLE", help="Title for new task (used with --create)")
    parser.add_argument("--description", metavar="DESC", default="", help="Description for new task (used with --create)")
    parser.add_argument("index", nargs="?", type=int, help="Task index to display")

    args = parser.parse_args()

    try:
        # Handle --create
        if args.create:
            if not args.title:
                print("Error: --title required with --create")
                sys.exit(1)
            print(f"Creating new task: {args.title}...")
            result = fetcher.create_issue("KAN", args.title, args.description)
            print(f"Successfully created {result['key']}")
            print(f"URL: {result['url']}")
            return

        if args.update:
            if not args.status:
                print("Error: --status required with --update")
                sys.exit(1)
            print(f"Updating {args.update} to {args.status}...")
            fetcher.transition_issue(args.update, args.status)
            print(f"Successfully transitioned {args.update} to {args.status}")
            return

        statuses = None if args.show_all else ["À faire", "En cours", "A CHECK"]
        status_name = "all statuses" if args.show_all else "To Do + En cours + A CHECK"

        print(f'Fetching tasks from {status_name}...\n')

        issues = fetcher.get_issues(statuses=statuses)

        if not issues:
            print("No tasks found.")
            return

        if args.index is not None:
            if 1 <= args.index <= len(issues):
                issue = issues[args.index - 1]
                print(f"[{issue['key']}] {issue['title']}")
                print(f"Status: {issue['status']}")
                print(f"Link: {issue['url']}")
                if issue['description']:
                    print(f"Description: {issue['description']}")
                if issue['attachments']:
                    for att in issue['attachments']:
                        print(f"Attachment: {att['url']}")
                if args.download_attachments and issue['attachments']:
                    print("\nDownloading attachments...\n")
                    fetcher.download_all_attachments([issue])
                return
            else:
                print(f"Error: Task index {args.index} not found (1-{len(issues)})")
                sys.exit(1)

        print(f"Found {len(issues)} task(s):\n")

        for index, issue in enumerate(issues, 1):
            print(f"{index}. [{issue['key']}] {issue['title']}")
            print(f"   Status: {issue['status']}")
            print(f"   Link: {issue['url']}")

            if issue['description']:
                desc = issue['description']
                if len(desc) > 200:
                    desc = desc[:200] + "..."
                print(f"   Description: {desc}")

            if issue['attachments']:
                filenames = [att['filename'] for att in issue['attachments']]
                print(f"   Attachments: {', '.join(filenames)}")

            print("")

        if args.download_attachments:
            print("Downloading attachments...\n")
            fetcher.download_all_attachments(issues)

    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
