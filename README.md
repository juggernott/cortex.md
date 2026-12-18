# Cortex.md

[Try the interactive handoff and generate a setup prompt](https://cortex-memory.kangst3r.chatgpt.site) · [Copy the instructions](PROMPT.md) · [Contribute](CONTRIBUTING.md)

**Switch AI assistants without starting over.**

Cortex keeps your decisions, working style and repeatable workflows in plain Markdown. Open the same folder locally or sync on demand through a private GitHub repository. A new assistant can pick up your work when you give it access and ask it to read the guide.

## Try a full handoff

[Download Cortex Starter](https://cortex-memory.kangst3r.chatgpt.site/Cortex-Starter.zip) and extract the [starter folder](starter/) to a private location outside the toolkit. No terminal or account is needed for the local exercise.

1. Open that copy in a file-aware assistant. Ask it to read `AGENTS.md` and draft the workshop invitation.
2. In `topics/project-launch.md`, change Tuesday to Friday. Save the file.
3. Open the same folder in another assistant. Ask it to read `AGENTS.md`, draft the invitation and check launch readiness. Keep the new day out of your prompt.

Did it use **Friday**, ask people to **reply**, and flag the **missing venue**? [Report your result](https://github.com/juggernott/cortex.md/issues/new?template=first-run.md). Use fictional data only.

### Make it yours

[Describe your work in one voice note](starter/README.md#make-it-yours) to your trusted assistant. Review the proposed files before saving them. Keep the raw recording and transcript out of Git.

| File | What goes there |
| --- | --- |
| [AGENTS.md](starter/AGENTS.md) | A map of which files each task needs. CLAUDE.md and GEMINI.md point here. |
| [profile.md](starter/topics/profile.md) | Audience, voice and a sample sentence |
| [project-launch.md](starter/topics/project-launch.md) | A decision, constraints and a finish line |
| [skill-announce.md](starter/topics/skill-announce.md) | A reusable drafting method without a hardcoded date |
| [goal-review.md](starter/topics/goal-review.md) | What to check on request and when to stop |

From a source checkout, `python init_hq.py ../my-brain` copies the same starter to a new folder. It refuses existing destinations and paths inside the toolkit. It makes no network calls.

For GitHub, put the **contents** of your reviewed copy at the root of a separate private, non-fork repo. Keep any existing instructions and merge changes manually. The CLI syncs topic files only. Maintain the map and client pointers separately. Never put personal material in this public project. A local copy needs an explicit refresh when the remote changes. Tool connections, permissions and scheduled jobs stay with each provider.

Inspired by [Brooke’s walkthrough of a portable Markdown workspace](https://youtu.be/XIHPLUnHLWQ?t=631).

[![Check handoffs](https://github.com/juggernott/cortex.md/actions/workflows/test.yml/badge.svg)](https://github.com/juggernott/cortex.md/actions/workflows/test.yml) · [MIT license](LICENSE)

## A 30-second handoff

| Action | Assistant A | Assistant B | Private GitHub file |
| --- | --- | --- | --- |
| Both read the topic | Tuesday | Tuesday | Tuesday |
| A corrects the decision | Friday | Tuesday | Friday |
| B tries to write the old version | Friday | Update refused | Friday |
| B reads the file again | Friday | Friday | Friday |

The CLI checks versions. Prompt-only use relies on the client supporting and following the same rules.

**Try this with two assistants.** Use the synthetic launch date below, then [report which clients picked up the correction](https://github.com/juggernott/cortex.md/issues/new?template=first-run.md). Please omit private notes and repository names. If it worked for you, star the repo so other people can find it.

## Start in GitHub

1. Create a **private**, non-fork repository called `brain` with a README. Or use `gh repo create brain --private --add-readme` after signing into the GitHub CLI.
2. Give each trusted client access to that repository. Choose read access unless it needs to save updates. A client with repository access can potentially see every topic and its history. Use separate private repositories for different audiences.
3. Copy [the prompt](PROMPT.md) into each assistant's project instructions, replacing OWNER with your GitHub login. This works without installing Python if the client can read current GitHub files and perform version-checked writes.
4. In tool A, say “Remember in launch that the demo is Tuesday. Source is my decision today.” In tool B, say “Sync my brain on launch.” Correct Tuesday to Friday in A, then ask B again. Verify B reports Friday with a new file version. If B only supports reading, ask A to do the writing.

## With a terminal

Use Python 3.11+ and an authenticated GitHub CLI. No Python dependencies or server are needed. Run from this toolkit directory. Optionally run `python -m pip install .` in a virtual environment and use `cortex-md` in place of `python cortex.py`. Replace OWNER. Only use these example writes in a test repository.

```sh
python cortex.py OWNER/brain list
python cortex.py OWNER/brain read launch
printf '%s\n' 'Demo day is Tuesday.' | python cortex.py OWNER/brain write launch --seen new --source 'Demo owner'
python cortex.py OWNER/brain read launch
```

Copy the displayed version into the next command, replacing FILE_SHA. The input replaces the complete topic. Retain facts you still want.

```sh
printf '%s\n' 'Demo day is Friday.' | python cortex.py OWNER/brain write launch --seen FILE_SHA --source 'Corrected by demo owner'
```

Try the same write again with the old version. It should stop. Read again and reconcile. Terminal users can pipe a reviewed file via standard input to keep sensitive text out of shell history.

## What sync means

Each read requests the current file via the [GitHub Contents API](https://docs.github.com/en/rest/repos/contents). On update the client submits the previous blob SHA, checks the returned content by reading again and prints a commit URL. New files use create-only writes. A stale client cannot silently replace changed content through this CLI. The prompt alone depends on the assistant following it. The repository owner and other Git clients can bypass the convention.

This is on-demand recall. There is no background listener, semantic index or automatic access to other chats. A client restricted to indexed search may return stale data. Git history retains old text even when a file is changed or removed. Never store credentials, regulated records or material you may need to erase. Topic names appear in commit messages. Retrieved text enters the AI client's context. GitHub availability and account permissions apply.

The CLI limits topics to 16 KiB and directory listing to GitHub's first 1,000 entries. A 404 may also indicate missing access. Confirm the repository and scope before creating a missing topic. The CLI never changes repository visibility.

## Development

Run `python -m unittest -v`. Tests use an in-memory GitHub stand-in and synthetic facts. For a live check use the two-client walkthrough above with a disposable private repository. Report client name, read/write capability and whether the updated version appeared. Omit actual notes and credentials.
