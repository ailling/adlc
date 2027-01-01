# The decisions of the gated walkthrough

`/walkthrough all-gated` plays the same story as `/walkthrough all`, but stops eleven times for you. Each time it makes a ticket in Linear, and goes on after your answer.

This page is also what the tasks read: `task linear:ask -- <name>` makes the ticket from the part with that name. So keep the lines `Step:`, `Role:`, `Title:`, `Blocks:`, `Answers:` and `Story:` as they are. What
stands between them and "In the walkthrough" goes into the ticket. `Story:` is the answer that lets the story go on; with "any" they all do.

| Step | Name | Kind | You answer as | What waits for it |
|---|---|---|---|---|
| 6 | `cut-1.3.0` | approval | release manager | the release branch |
| 7 | `uat-1.3.0-rc.1` | approval: here the story needs a **no** | QA lead | the deploy to UAT, which is refused |
| 7 | `commas` | **question** | product owner | the fix of APP-5 |
| 8 | `uat-1.3.0-rc.2` | approval | QA lead | the deploy to UAT |
| 9 | `signoff-1.3.0-rc.2` | approval | UAT reviewer | the change request |
| 10 | `production-1.3.0` | approval | CR approver | the merge into `main`, and the deploy to production |
| 12 | `excel` | **question** | product owner | the work on APP-2 |
| 14 | `uat-1.3.1` | approval | reviewer | the merge of the hotfix, and the deploy to UAT |
| 15 | `production-1.3.1` | approval | CR approver | the deploy to production |
| 17 | `uat-1.4.0-rc.1` | approval | QA lead | the deploy to UAT |
| 17 | `production-1.4.0` | approval | CR approver | the merge into `main`, and the deploy to production |

The names that begin with `uat-` and `production-` do more than stop the story: GitHub looks for that answer before it deploys that version there, and refuses without it.

## cut-1.3.0

Step: 6
Role: release manager
Title: Cut release 1.3.0 from dev?
Blocks: APP-1, APP-3
Answers: approve, reject
Story: approve

`dev` holds two changes that users do not have yet: the CSV export (APP-1) and the repair of null values (APP-3). Together they make 1.3.0.

- **approve**: the branch `release/1.3.0` is made, and QA gets the first candidate. Users notice nothing yet.
- **reject**: nothing is cut. Work on `dev` goes on.

## uat-1.3.0-rc.1

Step: 7
Role: QA lead
Title: May 1.3.0-rc.1 go to UAT?
Blocks: APP-1, APP-3
Answers: approve, reject
Story: reject

Open http://localhost:8002 to see the candidate. QA exported a report with the value "Smith, Jane", and the columns shifted: the comma inside the name is read as a new column (APP-5).

- **approve**: users who try it in UAT get files with shifted columns.
- **reject**: the bug is fixed first, and QA gets a second candidate.

### In the walkthrough

Ask it before the first block of the Human, and give the advice of `qa` with it. After the answer, and before the work of Agent 1, show that the gate is real. This is the only command that has to fail:

```bash
# expect: refused, because nobody approved rc.1 for UAT. UAT keeps running 1.2.4
task deploy -- uat 1.3.0-rc.1
```

## commas

Step: 7
Role: product owner
Title: How do we write a value with a comma in it?
Blocks: APP-5
Answers: A, B
Story: any

The ticket (APP-5) says that the columns must stay right, but not how. Both ways are normal CSV, and every spreadsheet reads them. Changing it later changes the files that users get.

- **A**: quotes only around a value that needs them: `"Smith, Jane",42`. The files look as they do now, except where it went wrong.
- **B**: quotes around every value: `"Smith, Jane","42"`. Every line looks the same, but every file changes, and gets a bit larger.

Advice of the engineer: A, because it changes the least.

### In the walkthrough

Ask it after the refused deploy, before the work of Agent 1. **With A**, run the blocks as they are. **With B**, the engineer gets the block of Agent 1 with these five lines instead; all the others stay the same, also the message of the commit:

```bash
perl -pi -e "s/^✅ CSV export works.*/✅ CSV export works, and all values are quoted (APP-1, APP-5 fixed)./" app/backlog.txt
    assert "all values are quoted" in BACKLOG.read_text(encoding="utf-8")
  --what "All values are quoted in the CSV export, so commas do no harm." \
  --checked "The new test checks that all values are quoted." \
  --risk "Low, but every exported file changes: the product owner decided this in Linear. Undo: revert this commit."
```

## uat-1.3.0-rc.2

Step: 8
Role: QA lead
Title: May 1.3.0-rc.2 go to UAT?
Blocks: APP-1, APP-3, APP-5
Answers: approve, reject
Story: approve

Open http://localhost:8002 to see the candidate. It is rc.1 plus the fix for commas.

- **approve**: UAT gets exactly this image, and users can try it.
- **reject**: it stays in QA. Say what is wrong.

## signoff-1.3.0-rc.2

Step: 9
Role: UAT reviewer
Title: Is 1.3.0-rc.2 what users need?
Blocks: APP-1, APP-3, APP-5
Answers: approve, reject
Story: approve

Open http://localhost:8003, and look at it as a user. QA looked whether it works; you look whether it helps.

- **approve**: you sign off this exact version. A later candidate needs a new sign-off.
- **reject**: it does not go out like this. Say what is missing.

## production-1.3.0

Step: 10
Role: CR approver
Title: May 1.3.0 go to production?
Blocks: APP-1, APP-3, APP-5
Answers: approve, reject
Story: approve

1.3.0 is the image that UAT signed off as 1.3.0-rc.2. Production runs 1.2.4 now. If it goes wrong, 1.2.4 comes back in about a minute.

- **approve**: the release goes into `main`, gets the version 1.3.0, and users get it.
- **reject**: production stays on 1.2.4.

## excel

Step: 12
Role: product owner
Title: What does the Excel file look like with more than one report?
Blocks: APP-2
Answers: A, B
Story: any

The ticket (APP-2) asks for an export to Excel, but does not say what happens with more than one report.

- **A**: everything on one sheet, below each other, as in the CSV export.
- **B**: a sheet for each report. Easier to read, but a formula over all reports is harder to make.

Advice of the engineer: A, because users know it from the CSV export.

### In the walkthrough

Ask it before the work of Agent 1. **With A**, run the blocks as they are. **With B**, the engineer gets the block with this one line instead:

```bash
perl -pi -e "s/^💡 Excel export is an idea.*/✅ Excel export works, with a sheet for each report (APP-2)./" app/backlog.txt
```

## uat-1.3.1

Step: 14
Role: reviewer
Title: May hotfix 1.3.1 go into main, and to UAT?
Blocks: APP-4
Answers: approve, reject
Story: approve

Production loses records that arrive late (APP-4). This hotfix repairs only that. It skips the release branch and QA, because it is urgent.

- **approve**: it is merged into `main`, gets the version 1.3.1, and goes to UAT for a quick check.
- **reject**: it is not merged. Production keeps losing late records until there is a better fix.

### In the walkthrough

Ask it after the advice of `reviewer`, before the merge.

## production-1.3.1

Step: 15
Role: CR approver
Title: May hotfix 1.3.1 go to production now?
Blocks: APP-4
Answers: approve, reject
Story: approve

Open http://localhost:8003 for the check in UAT: late records are kept, and the Excel export is still only an idea. Production runs 1.3.0 now, and that comes back if it goes wrong.

- **approve**: users get 1.3.1 right away.
- **reject**: production stays on 1.3.0, and keeps losing late records.

## uat-1.4.0-rc.1

Step: 17
Role: QA lead
Title: May 1.4.0-rc.1 go to UAT?
Blocks: APP-2
Answers: approve, reject
Story: approve

Open http://localhost:8002 to see the candidate. New since 1.3.1, which production runs: the Excel export (APP-2).

- **approve**: UAT gets exactly this image, and users can try it.
- **reject**: it stays in QA. Say what is wrong.

### In the walkthrough

Ask it after the advice of `qa`, before the block of the QA lead.

## production-1.4.0

Step: 17
Role: CR approver
Title: May 1.4.0 go to production?
Blocks: APP-2
Answers: approve, reject
Story: approve

1.4.0 is the image that ran in UAT as 1.4.0-rc.1, on http://localhost:8003. Production runs 1.3.1 now, and that comes back if it goes wrong.

- **approve**: the release goes into `main`, gets the version 1.4.0, and users get the Excel export.
- **reject**: production stays on 1.3.1. The Excel export waits.

### In the walkthrough

Ask it after the sign-off of UAT and the second advice of `release-manager`, before the block of the CR approver. Cutting 1.4.0 and the UAT sign-off have no ticket: you decided those for 1.3.0, and asking for this mode approves them.
