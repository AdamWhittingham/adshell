---
name: notify
description: Alert the user with ~/.adshell/bin/notify when something they asked you to watch happens. Use whenever the user asks to be told, alerted, pinged or notified when something finishes, passes, fails or changes ("let me know when CI passes", "watch the telemetry after this deploy", "tell me if errors go up", "monitor this PR"), and when such a watch reaches its result. Choose info for things that are good to know, and urgent for things the user must act on now.
---

# notify

`~/.adshell/bin/notify` has two levels. Use it in place of a plain sound, which the user can miss.

| Level | Use for | What the user gets |
| --- | --- | --- |
| `info` | Not urgent if missed: a task finished, CI passed, a PR was approved or merged, a review came in | A banner that goes away by itself and a soft sound. It stays in Notification Centre. |
| `urgent` | The user must act now: telemetry shows errors after their deploy, a revert is needed, production is down, a watch hit a failure they asked to hear about at once | A banner, a dialog that stays on screen until dismissed, and a sound and spoken message every 30 seconds until the dialog is dismissed (30 minutes at most). |

```sh
notify info "CI passed on #1234, ready to merge" --title "PR #1234" --url https://github.com/...
notify urgent "5xx rate 4% since #1234 deployed (was 0.1%)" --title "Revert #1234?" --url https://ui.honeycomb.io/...
notify ack        # stop a repeating urgent alert
notify log [N]    # show the last N notifications
```

Inside tmux, `notify` also marks your tmux window in the status bar: the tab turns white on green for `info` (it clears when the user looks at the window or sends a prompt in it) and white on red for `urgent` (it clears when the dialog is dismissed or `notify ack` runs). The tmux switcher shows a dot and name in the same colour. So run `notify` from your own session, not from a separate tmux pane.

## Writing the message

- Put what the user must act on first, with the evidence: "5xx rate 4% since #1234 deployed (was 0.1%)" is better than "telemetry alert".
- Keep the message to one line. The title names the thing (PR, deploy, job).
- Give `--url` for the place the user will go next (the PR, the Honeycomb query, the CI run). In an urgent dialog it becomes an "Open" button.

## Choosing the level

- If you are not sure, ask the user which level they want when they ask you to watch something. A watch can use both: `info` when the check passes, `urgent` when it fails.
- Do not use `urgent` for good news. A repeating alert for a passed check teaches the user to ignore it.
- For an `urgent` alert, also call the `PushNotification` tool with the same message. It reaches the user's phone when Remote Control is connected.

## Watching

Run the watch so it ends when the result arrives, then call `notify` from the same command, so the alert happens even if you are busy. For example, with Bash `run_in_background`:

```sh
until gh pr checks 1234 --json bucket --jq 'all(.[]; .bucket != "pending")' | grep -q true; do sleep 60; done
if gh pr checks 1234 --json bucket --jq 'any(.[]; .bucket == "fail")' | grep -q true; then
  notify urgent "CI failed on #1234" --title "PR #1234" --url https://github.com/...
else
  notify info "CI passed on #1234" --title "PR #1234" --url https://github.com/...
fi
```

Make sure every result (pass, fail, cancelled, timed out) sends a notification. A watch that only reports success stays silent on failure.

When you need to judge the result yourself (for example, reading Honeycomb queries for an error spike), check on a schedule with `/loop` or `ScheduleWakeup` and call `notify` when you find the change. Then tell the user in the chat what you found.
