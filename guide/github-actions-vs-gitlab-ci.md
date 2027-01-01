# GitHub Actions or GitLab CI?

Background reading, for when you have to choose between the two, or want to use this process on GitLab.

**Use the one where your code is.** Neither is a reason to move. This repo uses GitHub Actions, in [`ci.yml`](../.github/workflows/ci.yml).

## The differences that matter

In one sentence: GitHub builds a job from ready-made blocks, and GitLab runs a script in an image you choose.

| | GitHub Actions | GitLab CI |
|---|---|---|
| File | any number, in `.github/workflows/` | one, `.gitlab-ci.yml`, which can include others |
| When it runs | `on:`, per file | `rules:`, for the pipeline and per job |
| Order | jobs run side by side, unless `needs:` | `stages`, one after the other; `needs:` can skip ahead |
| Tools come from | actions, such as `setup-python` | the Docker `image` of the job |
| Getting the code | you ask for it (`actions/checkout`) | automatic |
| A pull request is tested | combined with its target | as the branch itself; [combined](https://docs.gitlab.com/ci/pipelines/merged_results_pipelines/) from Premium |
| Approval before a deploy | [required reviewers](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments); in a private repo only on Enterprise | [protected environments](https://docs.gitlab.com/ci/environments/protected_environments/), from Premium |
| Your own machine does the work | self-hosted runner | self-managed runner |
| Try it locally | [act](https://github.com/nektos/act), by a third party | [gitlab-ci-local](https://github.com/firecow/gitlab-ci-local), by a third party; the official [CI Lint](https://docs.gitlab.com/ci/yaml/lint/) checks the file |

The local tools imitate the real thing and [leave parts out](https://nektosact.com/not_supported.html), so do not rely on them alone.

## Make moving cheap

**Keep the logic out of the YAML.** The pipeline file prepares a machine and then calls `task test` and `task lint`, the same commands that you and your agents run locally. Then the
pipeline file is the small part. The same two checks on GitLab, as an example that has passed in `gitlab-ci-local` but has never run on GitLab:

```yaml
workflow:
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_BRANCH == "main" || $CI_COMMIT_BRANCH == "dev"

# has both Python and Node.js; made by a third party, so choose or build your own for real work
image: nikolaik/python-nodejs:python3.12-nodejs22

before_script:
  - npm install --global @go-task/cli

test:
  script:
    - python3 -m pip install pytest
    - task test

lint:
  variables:
    GIT_DEPTH: 0  # all history: commitlint compares with origin/main
  script:
    - git fetch origin +main:refs/remotes/origin/main
    - task setup
    - task lint
```

**What else you would have to move:** `task pr`, `task deploy` and the `wait:` tasks use GitHub's `gh`, and the images go to GitHub's registry.

**Two traps in the `lint` job:**

- It needs all history. By default both systems fetch only the newest commits.
- On GitHub it must check out the author's own last commit (`ref:` in `ci.yml`). The temporary merge commit that GitHub makes has a message that our rules refuse.
