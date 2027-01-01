# Who does what: a rule, an agent or a person

Use this page to decide who should do a step in your process, and to see how this repo divides the work.

| | Use it when | Example |
|---|---|---|
| ⚙️ **Rule** | there is one right answer, and a fixed rule finds it | run the tests, work out the version, deploy |
| 🤖 **Agent** | it needs reading and judgement, and someone can check the result | write a fix, solve a conflict, explore a candidate |
| 👤 **Person** | someone has to answer for it | merge, cut, clear, sign off, approve |

**Choose in this order.** Automate it if a rule can do it, use an agent if not, and keep the decision with a person. An agent that works out a version number is slower and less reliable than a rule.

## Who reviews

> **A person decides on every merge.** The [reviewer agent](agents.md) can read the change first and advise.

```mermaid
flowchart LR
    author["🤖 The author<br>writes the change,<br>its test and the<br>pull request"]
    tools["⚙️ Tools<br>run the tests,<br>compare the version"]
    reader["🤖 The reviewer<br>agent reads it,<br>and advises"]
    person{"👤 You, as<br>reviewer,<br>decide"}
    merged["merged"]
    author --> tools --> reader --> person
    person -- "yes" --> merged
    person -- "no: repair it" --> author
    classDef agent fill:#d9f2ec,stroke:#0f8f7a,color:#111
    classDef person fill:#ffe9c7,stroke:#b87a14,color:#111
    classDef tool fill:#e3e6fb,stroke:#4a55c4,color:#111
    classDef code fill:#f1f1f4,stroke:#77778a,color:#111
    class author,reader agent
    class tools tool
    class person person
    class merged code
```

**The author never reviews its own work.** It already believes that the change is right, so it overlooks the same thing twice. A reviewer starts fresh, with only the ticket, the change and the test results:

```text
@agent-reviewer review pull request 12
```

**A release pull request** is different. QA and UAT have approved that exact candidate, so nobody reads the code again. You only check the version once more.

**In the walkthrough** the reviewer agent reads all five pull requests of the tickets when Claude plays it, and Claude stops if it advises against a merge. When you play by hand, the review comment in step 5 is a fixed text, so your own reading is the real review.

**With one GitHub account** for you and your agents, GitHub cannot tell the author from the reviewer, so it cannot refuse an author who approves their own work. That rule is then an agreement.

## Step by step

This is who does the work in the [walkthrough](../walkthrough/README.md) when Claude plays it. By hand, you type the commands of the agents too.

| Work | Steps | Who |
|---|---|---|
| Write the change, its test and the pull request | 1, 2, 7, 12, 13 | 🤖 engineer |
| Solve a conflict | 4 | 🤖 engineer, proven by tests, reviewed by 👤 |
| Run the tests and the linters | every pull request and merge | ⚙️ GitHub |
| Review and merge a change | 3, 5, 7, 12, 14 | 🤖 reviewer advises, 👤 decides |
| Make the version tag | after a merge, and when a release is cut | ⚙️ semantic-release; 👤 decides if the [numbers differ](versioning.md#who-does-what) |
| Decide to release | 6, 17 | 🤖 release manager advises, 👤 decides |
| Test and clear the candidate | 7, 8, 17 | 🤖 QA advises, 👤 decides |
| Sign off in UAT | 9, 14, 17 | 👤 |
| Approve the change request | 10, 15, 17 | 👤, in steps 10 and 17 with advice of the 🤖 release manager |
| Go live, and go back if it fails | 11, 15, 17 | 👤 starts it, in step 11 with advice of the 🤖 release manager; ⚙️ a health check keeps the new version or brings the old one back |
| Bring fixes back into `dev` | 7, 11, 16, 17 | 👤 |

Normally an approval is a comment, and nothing enforces it. With `/walkthrough all-gated` you approve in Linear, and GitHub refuses a deploy to UAT or production without it: [play it with decisions](../walkthrough/steps-with-claude.md#play-it-with-decisions).

## Divide one step: testing for users

Most steps are a mix. Take acceptance testing in a project of your own:

1. ⚙️ **Turn every "done when" of a ticket into a test.** For a comma bug: export a report with the value "Smith, Jane", open the file, and check that the columns line up.
2. ⚙️ **Run it against the deployed candidate**, not on a laptop. [Playwright](https://playwright.dev) can control a real browser; for a page of plain text a simple HTTP test is enough.
3. 🤖 **Let an agent do what a script cannot:** try odd input, compare with the ticket, and write down what it saw. Turn what it finds into a fixed test.
4. 👤 **Let a person sign off.** Tests show that it works as written down. The UAT reviewer says whether that is what users need.
