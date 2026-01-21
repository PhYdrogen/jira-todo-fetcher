import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import List, Optional


def load_dotenv(env_path: str = None) -> dict:
    if env_path is None:
        env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    env = {}
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    env[key.strip()] = value.strip()
    return env


class JiraTodoFetcher:
    def __init__(self, email: str, api_token: str, base_url: str = "https://{email}.atlassian.net"):
        self.email = email
        self.api_token = api_token
        self.base_url = base_url
        self.auth = base64.b64encode(f"{email}:{api_token}".encode()).decode()

    def _make_request(self, url: str, data: dict = None, method: str = "GET") -> dict:
        headers = {
            "Authorization": f"Basic {self.auth}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        if data:
            data = json.dumps(data).encode("utf-8")

        req = urllib.request.Request(url, data=data, headers=headers, method=method)

        try:
            with urllib.request.urlopen(req) as response:
                content = response.read().decode("utf-8")
                if content:
                    return json.loads(content)
                return {}
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8") if e.fp else ""
            raise Exception(f"HTTP {e.code}: {e.reason} - {body}")

    def get_issues(self, project: str = "KAN", statuses: Optional[List[str]] = None, max_results: int = 50):
        if statuses is None:
            statuses = ["À faire", "En cours"]
        status_clause = " OR ".join(f'status = "{s}"' for s in statuses)
        url = f"{self.base_url}/rest/api/3/search/jql"

        payload = {
            "jql": f'project = {project} AND ({status_clause})',
            "fields": ["summary", "description", "attachment", "status", "project"],
            "maxResults": max_results,
        }

        data = self._make_request(url, payload, "POST")

        issues = []
        for issue in data.get("issues", []):
            fields = issue["fields"]
            description = self._extract_description(fields.get("description"))

            attachments = []
            if fields.get("attachment"):
                for att in fields["attachment"]:
                    attachments.append({
                        "id": att["id"],
                        "filename": att["filename"],
                        "url": f"{self.base_url}/secure/attachment/{att['id']}/{att['filename']}",
                    })

            issues.append({
                "id": issue["id"],
                "key": issue["key"],
                "title": fields["summary"],
                "description": description,
                "status": fields["status"]["name"],
                "attachments": attachments,
                "url": f"{self.base_url}/browse/{issue['key']}",
            })

        return issues

    def _extract_description(self, description) -> str:
        if not description:
            return ""

        if isinstance(description, str):
            return description

        if description.get("content"):
            return self._extract_text_from_content(description["content"])

        return ""

    def _extract_text_from_content(self, content) -> str:
        text = ""

        for node in content:
            if node.get("type") == "text":
                text += node.get("text", "")
            elif node.get("content"):
                text += self._extract_text_from_content(node["content"])

        return text

    def download_attachment(self, attachment_url: str, new_filename: str) -> Optional[str]:
        headers = {
            "Authorization": f"Basic {self.auth}",
        }

        parsed = urllib.parse.urlparse(attachment_url)
        encoded_path = urllib.parse.quote(parsed.path, safe='/')
        encoded_url = urllib.parse.urlunparse(parsed._replace(path=encoded_path))
        req = urllib.request.Request(encoded_url, headers=headers)

        try:
            with urllib.request.urlopen(req) as response:
                content = response.read()
        except urllib.error.HTTPError as e:
            raise Exception(f"HTTP {e.code}: {e.reason}")

        script_dir = os.path.dirname(os.path.abspath(__file__))
        downloads_dir = os.path.join(script_dir, "downloads")
        if not os.path.exists(downloads_dir):
            os.makedirs(downloads_dir)

        filepath = os.path.join(downloads_dir, new_filename)
        with open(filepath, "wb") as f:
            f.write(content)

        return filepath

    def download_all_attachments(self, issues):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        downloads_dir = os.path.join(script_dir, "downloads")
        if not os.path.exists(downloads_dir):
            os.makedirs(downloads_dir)

        for issue in issues:
            counter = 1
            for attachment in issue["attachments"]:
                try:
                    ext = os.path.splitext(attachment["filename"])[1]
                    new_filename = f"{issue['key']}-{counter}{ext}"
                    filepath = self.download_attachment(
                        attachment["url"],
                        new_filename,
                    )
                    if filepath:
                        print(f"Downloaded: {filepath}")
                    counter += 1
                except Exception as e:
                    print(f"Error downloading {attachment['filename']}: {e}")

    def get_transitions(self, issue_key: str) -> list:
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        data = self._make_request(url, method="GET")
        return data.get("transitions", [])

    def transition_issue(self, issue_key: str, to_status: str) -> bool:
        status_map = {
            "EN_COURS": "En cours",
            "TERMINE": "Terminé",
        }
        target_status = status_map.get(to_status)
        if not target_status:
            raise ValueError(f"Invalid status: {to_status}. Use EN_COURS or TERMINE")

        transitions = self.get_transitions(issue_key)
        transition_id = None
        for t in transitions:
            if t.get("name") == target_status:
                transition_id = t["id"]
                break

        if not transition_id:
            raise Exception(f"No transition found for status '{target_status}' on issue {issue_key}")

        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        payload = {"transition": {"id": transition_id}}
        self._make_request(url, payload, "POST")
        return True
