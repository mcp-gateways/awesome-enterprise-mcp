# Contributing

Add your product by opening a pull request that edits README.md. This page lists what belongs here, the rules for an entry, and what the automatic check does.

## What belongs in the hub

Products and projects for running MCP in organizations:

- Gateways
- Agent identity and access
- Managed MCP hosting
- MCP security scanners
- Registries
- Specifications

## Entry rules

- A closed-source product has a public docs page for the feature.
- An open-source repo is not archived, has a commit in the last 12 months, and has at least 100 stars.
- A product with a commercial offering qualifies by linking a public docs page for the feature instead of its repo, even if its open-source repo has fewer than 100 stars.
- This organization's own guides and lists go under "Guides and comparisons" and are exempt from the repo rule.
- Each product has one entry.

## Entry format

```
- [Name](https://link) - One factual sentence ending with a period.
```

- The description starts with a capital letter or a digit, ends with a period, and is at most 200 characters.
- Use no marketing words. Say what the product does.
- Keep entries in alphabetical order within the section, ignoring case.

## Affiliation

If you work for the vendor, contract for it, or are paid by it, say so in the pull request. If you have no tie to the product, say that instead.

## Automatic checks

When you open or update a pull request, a check reads your README.md and posts a comment. It looks at:

- The entry format and alphabetical order.
- Duplicate names and duplicate links.
- Banned and marketing words.
- That each link loads, and that any anchor in it exists.
- For GitHub repos, that the repo is not archived, was pushed to in the last 12 months, and has at least 100 stars.

Errors must be fixed before merging. Warnings, such as a site that refuses automated requests, are checked by a maintainer. A monthly run checks every link again and opens an issue if something broke.

## Comparison lists

The "best" lists in this organization are a separate matter. They have their own tests and do not take pull requests. Suggest a product for one by opening an issue in that list's repo.
