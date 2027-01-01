# Rolling back a release

Use this page when a version is live and something is wrong with it.

> **To roll back is to deploy the version from before.** Its image exists already, so nothing is built, merged or tagged.

```bash
# in your copy, adlc-walkthrough: what runs in production now?
task env:show
# expect: deployed: production 1.3.0 http://localhost:8004 (health: ok, ..., before: 1.3.1)
task deploy -- production 1.3.0
```

**Which version?** The last released one that was good, without a dash. The line of the last deploy names the version it replaced, such as `before: 1.3.0`. `gh release list` shows the others, except 1.2.4, the start of the walkthrough: that is only a tag.

**Does it ever happen by itself?** Yes, if the new version is not healthy right after the start: the deploy puts the version from before back, and turns red. It looks only once, so a
problem that shows up an hour later needs a person.

## Roll back, or repair with a hotfix?

- **Roll back** if the new version broke something that worked, or if you do not know the cause yet.
- **Go for the hotfix** if the version before has the bug too, or if the cause is clear, the fix is small, and users can wait for it.

If in doubt, roll back, and look for the cause afterwards.

## What to do after it

1. **Write it on the change request:** what was wrong, which version runs now, and since when. Open it again if it was closed.
2. **Repair `main` with a [hotfix](environments.md#a-hotfix).** The rollback changed production, not git: until you repair it, `main` still has the problem, and so does every branch from
   it. If 1.3.1 was bad, the repair is 1.3.2.
3. **If you use Linear**, move the tickets back by hand. They stay in Done.

Taking the change out again is a repair too, but call that commit a `fix`. A `revert` [makes no new version](versioning.md), so there would be nothing to deploy.

**Never move or delete the tag of the bad version**, and never use its number again.

## What a rollback does not do

- **It does not repair data.** Records that were lost or written wrongly stay that way. If your app has a database, check *before* a release that the old version can run on the new
  tables.
- **It does not ask whether you may.** Anyone with write access can start it. Only in a copy played with `/walkthrough all-gated` does GitHub check the approval in Linear: 1.2.4 is
  always allowed, and another release needs `approve` as the newest comment on its ticket. If Linear is down or the ticket is gone, switch the gates off, in the copy:
  `gh variable delete GATES`.
- **It does not work without GitHub and a runner.** If one of them is off, there is no `task deploy`.
