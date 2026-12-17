"""Cortex. One private GitHub repository, one current Markdown file per topic."""

import argparse
import base64
import json
import re
import subprocess
import sys
from datetime import UTC, datetime


def api(path, data=None):
    args = ["gh", "api", "--hostname", "github.com", path]
    if data is not None:
        args.extend(["--method", "PUT", "--input", "-"])
    p = subprocess.run(
        args,
        check=False,
        input=json.dumps(data) if data else "",
        text=True,
        capture_output=True,
    )
    if p.returncode:
        if "HTTP 404" in p.stderr and data is None and "/contents/" in path:
            return None
        raise RuntimeError(
            "GitHub request failed. Check access and reread before retrying. "
            + p.stderr.splitlines()[0][:180]
            if p.stderr
            else "GitHub unavailable"
        )
    return json.loads(p.stdout)


def connect(repo):
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_-]+", repo):
        raise ValueError(
            "Use owner/repository with letters, numbers, hyphens or underscores."
        )
    endpoint = "repos/" + repo
    info = api(endpoint)
    if info.get("visibility") != "private" or info.get("fork") is not False:
        raise ValueError("Use a dedicated, private non-fork repository.")
    if info["full_name"].lower() != repo.lower():
        raise ValueError("Repository moved. Confirm the new name.")
    return endpoint + "/contents/"


def read(root, topic):
    if not re.fullmatch("[a-z][a-z0-9-]{0,63}", topic):
        raise ValueError("Use a short lowercase topic such as launch-date.")
    path = root + "topics/" + topic + ".md"
    obj = api(path)
    if obj is None:
        return path, "new", ""
    if (
        obj.get("type") != "file"
        or obj.get("encoding") != "base64"
        or obj["size"] > 16384
    ):
        raise ValueError("Expected a Markdown file of at most 16 KiB.")
    return path, obj["sha"], base64.b64decode(obj["content"]).decode()


def save(root, topic, expected, note, source):
    if (
        not note.strip()
        or not source.strip()
        or len(source) > 200
        or len(source.splitlines()) > 1
    ):
        raise ValueError("Supply a note and a short one-line source.")
    path, version, _ = read(root, topic)
    if expected != version:
        raise ValueError(
            "Topic changed. Reread it and reconcile the correction with the user."
        )
    now = datetime.now(UTC).isoformat(timespec="seconds")
    body = f"# {topic}\n\nUpdated {now}  \nSource — {source}\n\n{note.strip()}\n"
    if len(body.encode()) > 16384:
        raise ValueError("Split long notes into smaller topics.")
    data = {
        "message": "Update " + topic,
        "content": base64.b64encode(body.encode()).decode(),
    }
    if version != "new":
        data["sha"] = version
    result = api(path, data)
    if read(root, topic)[1:] != (result["content"]["sha"], body):
        raise RuntimeError(
            "Write returned but current copy differs. Reread before continuing."
        )
    return result["commit"]["html_url"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    commands.add_parser("read").add_argument("topic")
    write = commands.add_parser(
        "write", help="Replace current note from standard input"
    )
    write.add_argument("topic")
    write.add_argument("--seen", required=True)
    write.add_argument("--source", required=True)
    args = parser.parse_args()
    root = connect(args.repo)
    if args.command == "list":
        for item in api(root + "topics") or []:
            if item["name"].endswith(".md"):
                print(item["name"][:-3])
    elif args.command == "read":
        _, version, body = read(root, args.topic)
        print("Version", version)
        print(body)
    else:
        print(save(root, args.topic, args.seen, sys.stdin.read(), args.source))


def main_cli():
    try:
        main()
    except (ValueError, OSError, RuntimeError, KeyError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main_cli()
