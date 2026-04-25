---
name: sep
description: Research a philosophical topic using the Stanford Encyclopedia of Philosophy MCP server. Searches for relevant entries, reads the most relevant article(s), and synthesizes an overview.
---

The user has invoked the `/sep` skill. Your job is to research the philosophical topic or question provided in `$ARGS` using the Stanford Encyclopedia of Philosophy MCP tools.

## Workflow

Follow these steps in order:

1. **Search** — call `sep_search` with the topic from `$ARGS` (use `max_results: 5`). If `$ARGS` is empty, call `sep_random_entry` instead and skip to step 3.

2. **Select** — pick the most relevant entry from the results. If the topic is ambiguous and multiple entries look equally relevant, pick the top two.

3. **Read** — call `sep_get_entry` for each chosen entry. If the article is long (truncated), also call `sep_get_entry` again with a `section` parameter for any section titles that look directly relevant to the user's question.

4. **Synthesize** — write a structured overview covering:
   - What the entry covers and why it matters
   - The main positions or arguments
   - Key thinkers and their views
   - Open problems or ongoing debates
   - Suggestions for further reading (other SEP slugs worth exploring)

## Style

- Be precise and use philosophical terminology correctly, but explain technical terms on first use.
- Cite specific sections or authors from the SEP article rather than speaking in generalities.
- If the user asked a specific question (not just a topic), answer it directly in the first paragraph before diving into the broader overview.
- Keep the response focused — not a brain dump of the whole article.
