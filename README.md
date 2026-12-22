# AI wrap

Your year with Claude as a tap-through story: boldest build, best save, longest battle, and the time Claude got it wrong. Claude finds the moments in your own history, you approve the words, and you get a page and a picture to share.

**See one:** https://YOUR-GITHUB-NAME.github.io/ai-wrap/ (tap **Make mine** there if you don't want to install anything)

## Claude Code

```bash
claude plugin marketplace add YOUR-GITHUB-NAME/ai-wrap
claude plugin install ai-wrap@kanisha-ai-wrap
```

Start a new session and run:

```
/ai-wrap:year-wrap
```

It needs Python 3. Without it, Claude works from what you tell it.

## Claude app

Download [`year-wrap.skill`](year-wrap.skill), add it as a skill if your plan or organization allows that, and ask Claude to "make my AI wrap". It works from your memory and past chats, so those need to be on.

## Privacy

- The script reads your history on your own computer and makes no network calls. It masks likely passwords, keys, emails and IP addresses before printing anything, but no mask catches everything.
- Claude then reads what the script prints, the same way it reads anything else in a session.
- Nothing is posted. You approve every card first, and you can edit them in the page.
- The page loads two fonts from Google Fonts. It works without them.
- If your history comes from work, check your employer's rules before you share.

## Missing months?

Claude Code deletes session transcripts after 30 days by default. To keep more for next year, raise `cleanupPeriodDays` in `~/.claude/settings.json`. Transcripts can contain secrets, so weigh that up first.

Not made by or affiliated with Anthropic or Spotify.
