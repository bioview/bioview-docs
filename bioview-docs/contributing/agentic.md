# AI Policy

Contributions developed with coding agents, including Claude Code, Codex, Copilot, Cursor, Gemini, and local LLMs, follow the same [contribution guidelines](contribution-guidelines.md) and review process as other contributions. While we appreciate proactive identification of an assistive agent, the project does not have a strict requirement on contributors to identify the tools used to prepare a change. Regardless of how a contribution was implemented, every contribution must satisfy the following criteria -

## 1. Code Hygiene

We want BioView to remain readable, clean, and maintainable. A part of this consists of ensuring code changes do not come with unnecessary cruft or unnecessarily verbose code (such as overtly defensive code that is very common with AI agents). *Remember, quality over quantity*

- **Follow [coding guidelines](contribution-guidelines.md#code-rules) and [naming conventions](../architecture/conventions.md):** Keep non-technical and non-essential narrative comments reserver for docs, try minimizing unnecessary compatibility shims (another common AI-ism), and above all, respect functional concepts to minimize code duplication.
- **Keep code submissions focused:** Your contributions should be as targeted and self-contained as possible. Avoid reformatting and modifying files and functions that do not need to be touched. Do not add unnecessary speculative helpers, unnecessary duplication of constants, duplicated logic, and wasteful tests that are not really useful.
- **Test, test, test!** Before submitting pull reviews for merge, ensure that you have gone over the implementation, that you have unit tests providing proper coverage, and most importantly, that you have tested the code in experimentation yourself. *Of course, if your submission has failing unit tests, do not expect them to be merged. Tests are necessary, but not sufficient.*

## 2. Manual Review

Out of courtesy to the maintainers, please ensure that:

- **You have reviewed the full diff yourself, as a reviewer would.** Generated code that you have not read should not go into a pull request under your name.
- **Test the behavior you changed and anything downstream impacted by it.** This should not only include static testing but also actual experimental verification.
- Please review any replies an agent drafts on your behalf before posting them and remove claims you cannot support.

> When in doubt, ask yourself the question - "If I am a maintainer and someone new keeps submitting 10k LoCs for me to review and merge, most of which turn out to be low-quality, would I want to accept their submissions?"

## 3. Explainability

We understand that English is not everyone's first language so **using an AI agent to craft responses is completely acceptable**. However, that does not preclude you from being able to fully articulate and explain the end-to-end technical details behind any code contributions made, without an agent assisting you.

- Write a technically descriptive pull request that details changes, with a focus on architectural decisions made and tradeoffs chosen for/against, any security/privacy implications, any accessibility concerns, validation methodology, and so on, preferably in your own words.
- You are responsible for answering review questions about any line of code: why it is there, what breaks if it is removed, why this approach and not another, whether it was tested, yada yada. Thus, remove or revise any part of a change whose behavior or rationale you cannot explain during review.
- Ensure that you communicate design decisions with a corresponding pull request in the [documentation](http://github.com/bioview/bioview-docs) so that future developers and users know the essentials of how to use your code and are not left in the dark.

## Supporting Tools

In order to help out new users that may not have a properly set-up prompt for AI agents as well as ensure code consistency, ```bioview``` ships with agent instructions in an **`AGENTS.md`** file placed at repository root. This instructs coding agents on -

- Setup and check commands,
- Architecture description and rationale,
- Coding rules and conventions, and
- Forbidden actions that an agent must not do.

**`AGENTS.md`** is the cross-tool standard read by almost every LLM automatically. If your agent does not do so, simply point it to read the file manually. If you want to be absolutely sure of your changes, settle design questions (especially major ones such as a new subsystem, a new file format, a new dependency) with the maintainer **before** your agent builds them.
