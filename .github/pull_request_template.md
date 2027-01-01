<!--
"task pr" fills this in: it asks for what it cannot find by itself, and opens the pull request.
Title: type(APP-n): what changed. When this is squash-merged the title becomes the commit, so its type decides the version.
-->

## Why
<!-- The problem or the wish, in one or two sentences. -->

Ticket: APP-

## What changed
<!-- What a user of the app notices. Not a list of files. -->

## How it was checked
<!-- What the new tests check, and what you tried yourself. Name any conflict you resolved. The numbers go under Tests. -->

## Tests
<!-- "task pr" runs the tests and fills this in: tests per kind, and the coverage. By hand: paste what "task test:report" prints. -->

## Risk and undo
<!-- What could go wrong, and how to go back. "Low, revert this commit" is a fine answer. -->

## Review
<!-- Not for the author. A person or another agent ticks these, after looking for themselves. -->

- [ ] **The version is right.** `task pr:check -- <branch>` gives no warning, and the type in the title is honest: something new for users is `feat`, a repair is `fix`. If there is a warning, only a person can settle it
- [ ] It does what "What changed" says, and nothing else
- [ ] A test covers it

## Version
<!-- From here on: paste what "task pr:summary" prints. It counts the commits, recommends a version and compares that with VERSION. -->

## Commits
<!-- The last 50 at most, newest first. -->

<!-- end of the commits -->
