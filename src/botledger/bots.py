"""Known AI crawlers, grouped by why they visit."""

from __future__ import annotations

from dataclasses import dataclass

TRAINING, SEARCH, USER = "training", "search", "user"
PURPOSE = {
    SEARCH: "builds an index that AI answers cite",
    USER: "fetches a page because a person asked",
    TRAINING: "collects text to train models",
}


@dataclass(frozen=True)
class Bot:
    token: str
    company: str
    purpose: str


# Purposes follow what each company documents. A few search crawlers, such as Applebot, may also
# feed training; they are listed under the use a site owner would lose by blocking them.
BOTS = [
    Bot("GPTBot", "OpenAI", TRAINING),
    Bot("OAI-SearchBot", "OpenAI", SEARCH),
    Bot("ChatGPT-User", "OpenAI", USER),
    Bot("ClaudeBot", "Anthropic", TRAINING),
    Bot("Claude-SearchBot", "Anthropic", SEARCH),
    Bot("Claude-User", "Anthropic", USER),
    Bot("PerplexityBot", "Perplexity", SEARCH),
    Bot("Perplexity-User", "Perplexity", USER),
    Bot("Googlebot", "Google", SEARCH),
    Bot("bingbot", "Microsoft", SEARCH),
    Bot("Applebot", "Apple", SEARCH),
    Bot("DuckAssistBot", "DuckDuckGo", SEARCH),
    Bot("Amazonbot", "Amazon", TRAINING),
    Bot("Amzn-SearchBot", "Amazon", SEARCH),
    Bot("Amzn-User", "Amazon", USER),
    Bot("meta-externalagent", "Meta", TRAINING),
    Bot("meta-externalfetcher", "Meta", USER),
    Bot("Bytespider", "ByteDance", TRAINING),
    Bot("CCBot", "Common Crawl", TRAINING),
]


def identify(user_agent: str) -> Bot | None:
    text = user_agent.lower()
    return next((bot for bot in BOTS if bot.token.lower() in text), None)
