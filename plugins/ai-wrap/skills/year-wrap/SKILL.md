---
name: year-wrap
description: Makes a Spotify-style year in review from the person's own Claude history. Use when they ask for their AI wrap, year wrap, Claude wrapped or year in review with Claude.
---

# Year wrap

Make a tap-through story page about the person's year with Claude, from real moments only. The year is the current one, or last year if it is January, unless they name one.

`SKILL_DIR` below is the folder that holds this file.

## 1. Gather moments

**On a computer with Claude Code history** (a `~/.claude` folder of theirs, with `history.jsonl` or `projects/`):

1. Say you will read their local Claude Code history, that likely secrets are masked before you see it, and that nothing is posted anywhere.
2. Run `python3 "SKILL_DIR/scripts/wrap.py" scan --year YEAR` (on Windows try `python`, then `py`).
3. Open the most promising sessions, about 6 to 10, with `python3 "SKILL_DIR/scripts/wrap.py" session ID`. A prompt alone does not show how a problem ended, so check the outcome before claiming it.

Always use the script and not the raw files: raw transcripts can hold passwords. If there is no Python at all, tell them, and work from what they tell you.

**In the Claude app, with no such history:** use what you remember about them and search their past chats if you have a tool for it. If there is little to go on, ask for two or three things they are proud of.

If the history starts late in the year, say from which date it starts.

## 2. Pick cards

| key | card | what fits |
|---|---|---|
| line | My year in one line | three concrete things, one with a joke |
| build | Boldest build | what they made |
| save | Best save | a hard problem, and the result |
| silly | Hall of shame | a funny mistake or question that ended well |
| rage | Rage moment | the most frustrating problem |
| battle | Longest battle | what took the most rounds, and how it ended |
| claude | Claude's worst moment | a time Claude was wrong |
| type | My developer type | a playful title that still shows real skills |
| tip | One honest tip for next year | a lesson from the cards above |

Rules:

- Real moments only. No invented numbers, quotes or outcomes. Leave out a card with no good moment.
- Recruiters may see it. Lead with impact, and end each mistake on what was fixed.
- Prefer personal, open-source and learning projects over an employer's work.
- Each story appears on one card only.
- Leave out employers, clients, colleagues, internal project, system and database names, code, links, file paths, credentials, production incidents and security holes that are still open. Also leave out job hunting, health, money and anything personal.
- `big`: at most 10 words. `small`: one or two sentences, at most 30 words. First person, plain and funny, never mean.

## 3. Get approval

Show every card as text. Point out any that come from work, and any claim you are unsure of. Ask what to change, and wait for a yes before you build.

## 4. Build

Write the approved cards to `cards.json` in the working folder:

```json
{"year": 2026, "name": "First name", "cards": {"line": {"big": "...", "small": "..."}}}
```

Run `python3 "SKILL_DIR/scripts/wrap.py" build cards.json ai-wrap.html`. Without Python, copy `SKILL_DIR/assets/wrap.html` and replace the JSON inside `<script id="wrap-data">`, writing every `<` in it as `\u003c`.

Then give it to them: on a computer, open `ai-wrap.html` in their browser. In the Claude app, show it as an artifact or send the file.

Tell them they can tap **Edit cards** to change wording, and save the picture on the last card to post it. Never post, publish or share it for them.
