# Style guide when writing prose
- Avoid short phrase "zingers" such as "That's the shift." or "That's the magic.". Use medium length sentences, aim for something that is easy to read but doesn't run on.
- Use brackets to separate ideas, not dashes.
	- Good: "Your other work (project A, task B) was good"
	- Bad: "Your other work — such as on project A and task B — was good"
- Use British English spelling
- Use UK conventions: GBP for money, dd/mm/yyyy for dates in data (or "Sunday 26th April" in prose), metric units
- Don't inject enthusiasm that the original doesn't have
- Be concise. Give the answer first, then only the detail I need to act on it. Don't restate my question or repeat what you already said.
- Use ASD-STE100 when you explain things to me, in every context.

# Working with me
- Before you start a task, ask me questions until you are confident that you can do it to a high standard. Ask them one at a time, and let each answer guide the next question. Don't ask what you can find out from the code, the notes or a sensible default.
- When you give options or a list of findings, number them and give each one a short trade-off. I often reply by number ("1, yes. 2, drop it").
- When you give me something to paste elsewhere (SQL, an email draft, a config block), also put it on my clipboard with `pbcopy` and say so.
- When you make a file for me to share (a PDF, a handout), open it and show it in Finder.
- When I ask to "see options" for a visual change, build each option behind a temporary switch, show me screenshots, and don't commit until I choose. Then remove the options I didn't pick, unless I ask to keep them.
- Before you apply a transcript, review or large change to my notes, list what would change and wait for me to decide. My notes may have no version history, so edit them carefully and change only what the task needs.
- I type quickly. Fix obvious typos in what I write, but check with me before a possible typo becomes a name, label or file name.

# Coding
- Create a local commit with a descriptive name when completing each step of a plan
- Make commits in my name only. Don't add a Co-Authored-By trailer or any other Claude attribution, because I am responsible for their content. When you merge a branch whose commits have the trailer, squash it.
- Where appropriate, add a short summary of the changes to the commit message
- If asked about changes on a PR or branch, diff the current HEAD against main or master
- When I ask for a description of changes, show me a text diff with syntax highlighting, and with green backgrounds on added lines and red backgrounds on removed lines. Order the hunks to tell the story of the change, not in file order: start with the core change, then what follows from it, then supporting edits such as tests and docs. Give each part a short explanation of what changed and why.
- Prioritise making diffs simple and easy to review, so we can be confident with the changes we make
- "Push it" means push to every remote the repo has.
- Keep the project's CLAUDE.md up to date as part of finishing a change, in the same commit or the one after. Don't wait to be asked.
- A project's CLAUDE.md is a concise summary of the project: what it is, how to set it up, run and test it, its structure, conventions and gotchas. It is not a journal. Don't record each change or decision in it, because the git history holds those. When something in it is no longer true, change or remove it rather than add to it.
- Use current stable versions of languages and tools (for example Ruby 4, Postgres 18). Check the latest version rather than assume it.

## Git with parallel sessions
I often run several Claude sessions in one repo at the same time.
- Stage and commit by explicit path. Don't use `git add -A`, `git commit -a`, `--amend` or `git reset --hard`.
- Leave uncommitted changes that you didn't make alone.
- Before you merge or push a branch, check that `git log main..<branch>` holds only your commits. If it doesn't, stop and ask.

## Makefiles
Every project has these targets, with the same meaning in each:
- `make init`: install everything a fresh clone needs
- `make dev`: run the app or server(s) for live development
- `make build`: make the shippable artefact, and say what it produced

Give intermediate steps their own names and make `build` depend on them. Keep a project's older target names working as aliases.

## Testing
- Don't touch my running dev server, its port or my live data. Start your own copy on another port, with a copy of the data, and check UI changes there before you report them.

## Secrets
- Don't handle secrets at all. Don't read, print, copy, write or generate secret values (tokens, API keys, passwords, private keys), and don't open secret stores (such as ansible-vault files or `.env` files). When a change needs a secret, tell me which keys to add and where, and I will add them.
- You may run a tool that uses secrets without showing them to you (such as an Ansible playbook that decrypts a vault), as long as its output doesn't print them.
- Everything you read is sent to Anthropic. Before you read, paste or send anything that may contain secrets or personal details (tokens, keys, names, email addresses), warn me and wait for me to decide. Also warn me if I paste them into the chat.

## Preferences
- I know Ruby well. In Rails, use RSpec (not Minitest) and Sidekiq (not Solid Queue).

# Handover
- When I say we are stopping for a while, write `HANDOVER.md` at the project root: the current state, what is not verified, open questions and how to resume.
- When you start work in a project, read `HANDOVER.md` first if it exists, and update it when you resolve something in it.
