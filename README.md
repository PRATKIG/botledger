<p align="center"><img src="assets/logo.svg" width="88" alt="Botledger logo"></p>
<h1 align="center">Botledger</h1>
<p align="center"><b>Finds AI crawlers in server logs</b></p>
<p align="center">
  <a href="https://github.com/PRATKIG/botledger/actions/workflows/tests.yml"><img src="https://github.com/PRATKIG/botledger/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
</p>

**Botledger is a free, open-source log analyzer for AI crawlers.** It reads your nginx or Apache access log and shows which AI bots visit, why they came, which pages they read and where they hit errors. Analytics tools that run in the browser miss most of these visits.

## Quick answers

| Question | Answer |
|---|---|
| **What is Botledger?** | A free command-line tool that finds AI crawlers in server logs |
| **Who is it for?** | Site owners, SEO teams and server admins deciding which AI bots to allow |
| **What do I give it?** | An nginx or Apache access log |
| **What do I get?** | Every AI bot that visited, its purpose, its top pages and its errors |
| **What does it need?** | Python 3.10 or newer, nothing else |
| **Does it cost anything?** | No. It is open source under the MIT license, with no API key or account |

**Jump to:** [Why it exists](#why-it-exists) · [Install](#install) · [Examples](#examples) · [How it works](#how-it-works) · [Limits](#limits) · [FAQ](#faq)

## Why it exists

AI companies send crawlers to websites every day. Some collect text to train models, some build the search index behind AI answers, and some fetch a page because a person just asked about it. Most analytics tools never show them, because they count browsers that run JavaScript.

Your server log records every one of these visits. Botledger reads it and sorts the bots by purpose, so you can see whether AI search is reading the pages you care about and whether it is running into errors.

## Install

```bash
pip install git+https://github.com/PRATKIG/botledger
```

It needs Python 3.10 or newer and nothing else.

## Try it

```bash
botledger /var/log/nginx/access.log
botledger access.log access.log.1.gz --json
ssh server cat access.log | botledger -
```

## Examples

### See a full report

`examples/access.log` is generated sample data.

```text
$ botledger examples/access.log --top 5

600 requests, 196 from AI crawlers

Search: builds an index that AI answers cite
  Googlebot               60 hits     6 pages    8 errors     1 MB  14 Dec  read robots.txt
  OAI-SearchBot           24 hits     6 pages    5 errors   415 KB  14 Dec  read robots.txt
  PerplexityBot           22 hits     5 pages    7 errors   394 KB  14 Dec  read robots.txt
  Claude-SearchBot        12 hits     4 pages    1 errors   192 KB  14 Dec  read robots.txt

User: fetches a page because a person asked
  ChatGPT-User            18 hits     5 pages    2 errors   334 KB  14 Dec

Training: collects text to train models
  GPTBot                  40 hits     6 pages    5 errors   724 KB  14 Dec  read robots.txt
  ClaudeBot               20 hits     5 pages    3 errors   389 KB  13 Dec  read robots.txt

Pages AI search reads most
     22  /
     22  /guides/setup
     17  /pricing
     17  /compare
     10  /guides/api

Errors served to AI crawlers
     23  404  /old-guide
      8  500  /api/report
```

### Look at one bot

Botledger reads standard input, so you can filter the log first:

```text
$ grep GPTBot examples/access.log | botledger - --top 3

40 requests, 40 from AI crawlers

Training: collects text to train models
  GPTBot                  40 hits     6 pages    5 errors   724 KB  14 Dec  read robots.txt

Errors served to AI crawlers
      3  404  /old-guide
      2  500  /api/report
```

## How it works

Bots are grouped by purpose, because each group calls for a different decision:

| Group | Examples | What it means |
|---|---|---|
| Search | OAI-SearchBot, PerplexityBot, Googlebot | Feeds the index AI answers cite. Errors here cost visibility. |
| User | ChatGPT-User, Claude-User | A person asked about your page just now. |
| Training | GPTBot, ClaudeBot, CCBot | Collects text for models. Blocking it is a policy choice. |

- **Streaming.** Lines are read one at a time, so memory grows with distinct pages, not log size.
- **Query strings are dropped**, so tracking parameters do not split a page into many.
- **Unreadable lines are counted and shown.** If nothing matches, it exits with an error rather than reporting zero bots.

## Limits

- User agents can be faked. Before you act on a surprising number, check the IP addresses against the ranges the company publishes.
- Requests answered by a CDN cache may never reach your server's log.
- It reads the combined log format. JSON logs need converting first.

## FAQ

### How do I see if AI bots are crawling my website?

Run `botledger /var/log/nginx/access.log`. Bots identify themselves in the user agent, which your server writes to its log.

### What is the difference between GPTBot, OAI-SearchBot and ChatGPT-User?

All three belong to OpenAI. GPTBot collects content that may train models, OAI-SearchBot surfaces sites in ChatGPT search, and ChatGPT-User visits when a person's request needs your page.

### Should I block AI crawlers?

It depends on the group. Blocking training bots is a policy choice. Blocking search bots can take you out of AI answers. Botledger shows each group separately so you can decide.

### Which AI bots does it recognise?

GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User, Googlebot, bingbot, Applebot, DuckAssistBot, Amazonbot, Amzn-SearchBot, Amzn-User, meta-externalagent, meta-externalfetcher, Bytespider and CCBot.

### Why does Google Analytics not show AI crawlers?

It relies on JavaScript running in a visitor's browser. Most crawlers only download the page, so nothing is counted.

### Where is my access log?

On many Linux servers it is `/var/log/nginx/access.log` or `/var/log/apache2/access.log`. On shared hosting, look for "raw access logs" in the control panel.

### What should I do about the errors it finds?

Fix the ones search bots hit first. A page that returns 404 or 500 to a search crawler cannot be used in its answers.

### Does my log leave my computer?

No. Botledger makes no network requests.

## More free tools

- [Citesharp](https://github.com/PRATKIG/citesharp) scores a page for AI search readiness
- [Mentionmesh](https://github.com/PRATKIG/mentionmesh) tracks brand mentions in AI answers
- [Docsweft](https://github.com/PRATKIG/docsweft) generates and checks llms.txt

Found a bug or missing something? [Open an issue](https://github.com/PRATKIG/botledger/issues).

## Development

```bash
git clone https://github.com/PRATKIG/botledger && cd botledger
pip install -e .
python -m unittest discover -s tests
```

## License

MIT

## About the author

Hi, I'm Prateek. I founded [SettleBuddy](https://settlebuddy.io), one AI app for your whole move to a new country. It covers visas, housing, learning the language and settling in.

Made by **Prateek Singh** ([Instagram](https://www.instagram.com/yours_trulyprateek/)), founder of **SettleBuddy** ([settlebuddy.io](https://settlebuddy.io))
