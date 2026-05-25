# GitHub Tool Sequences Reference

## Tool Inventory (mcp-github, 16 core tools)

| Tool | Risk | Approval | Purpose |
|------|------|----------|---------|
| `search_repos` | read | no | Find repositories by query |
| `get_repo` | read | no | Repo details (default branch, stats) |
| `list_branches` | read | no | All branches with protection status |
| `get_file_contents` | read | no | Read file (decoded from base64) |
| `search_code` | read | no | Search code across repos |
| `list_pull_requests` | read | no | List PRs by state |
| `get_pull_request` | read | no | PR details with merge status |
| `get_pr_diff` | read | no | Full diff for a PR |
| `create_review` | write | **yes** | Submit PR review with comments |
| `create_issue` | write | no | Create issue |
| `update_issue` | write | no | Update issue fields |
| `create_pull_request` | write | **yes** | Open new PR |
| `merge_pull_request` | write | **yes** | Merge PR (merge/squash/rebase) |
| `create_branch` | write | no | Create branch from SHA |
| `delete_branch` | destructive | **yes** | Delete branch |
| `delete_repo` | destructive | **yes** | Delete repository (irreversible) |

## Sequence: Full PR Review (4-5 calls)

```
1. get_pull_request(owner: "org", repo: "repo", number: 42)
   → {title, author, base: "main", head: "feat/auth", additions: 150, deletions: 30, mergeable: true, ci_status: "success"}

2. get_pr_diff(owner: "org", repo: "repo", number: 42)
   → Full unified diff with file paths and line numbers

3. [Optional] get_file_contents(owner: "org", repo: "repo", path: "src/auth.rs", ref: "feat/auth")
   → Full file for context when diff alone is insufficient

4. create_review(
     owner: "org",
     repo: "repo",
     number: 42,
     event: "REQUEST_CHANGES",  # or "APPROVE" or "COMMENT"
     body: "## Review Summary\n\n2 blocking issues, 1 suggestion.",
     comments: [
       {path: "src/auth.rs", line: 45, body: "Missing null check — will panic on empty input"},
       {path: "src/auth.rs", line: 72, body: "SQL injection risk: use parameterized query instead"}
     ]
   )
```

## Sequence: Create Issue from Bug Report (1-2 calls)

```
1. [Optional] search_code(query: "function_name repo:org/repo")
   → Find relevant code to reference in the issue

2. create_issue(
     owner: "org",
     repo: "repo",
     title: "fix: null pointer in auth middleware when token is empty",
     body: "## Description\nAuth middleware crashes when Bearer token header is present but empty.\n\n## Steps to Reproduce\n1. Send request with header `Authorization: Bearer `\n2. Server panics at src/auth.rs:45\n\n## Expected\nReturn 401 Unauthorized\n\n## Actual\nServer panic (500)\n\n## References\n- Related to PR #42",
     labels: ["bug", "priority:high", "auth"]
   )
```

## Sequence: Feature Branch Workflow (3 calls)

```
1. get_repo(owner: "org", repo: "repo")
   → {default_branch: "main", latest_sha: "abc123"}

2. create_branch(
     owner: "org",
     repo: "repo",
     branch: "feat/add-oauth-support",
     sha: "abc123"
   )

3. create_pull_request(
     owner: "org",
     repo: "repo",
     title: "feat(auth): add OAuth2 support",
     body: "## Changes\n- Add OAuth2 flow\n- Add token refresh\n\n## Testing\n- Unit tests added\n- Manual testing against staging",
     head: "feat/add-oauth-support",
     base: "main"
   )
```

## Sequence: Safe Merge (3 calls)

```
1. get_pull_request(owner: "org", repo: "repo", number: 42)
   → Verify: mergeable=true, ci_status="success", reviews_approved >= 1

2. merge_pull_request(
     owner: "org",
     repo: "repo",
     number: 42,
     method: "squash",  # squash for features, merge for releases
     commit_title: "feat(auth): add OAuth2 support (#42)"
   )

3. delete_branch(owner: "org", repo: "repo", branch: "feat/add-oauth-support")
   → Clean up merged branch
```

## Review Event Types

| Event | When to Use |
|-------|-------------|
| `APPROVE` | No blocking issues, CI passes, code is correct |
| `REQUEST_CHANGES` | Blocking issues that must be fixed before merge |
| `COMMENT` | Non-blocking feedback, questions, or suggestions |

## Merge Methods

| Method | When to Use |
|--------|-------------|
| `squash` | Feature branches — clean single commit on main |
| `merge` | Release branches — preserve full history |
| `rebase` | Small fixes — linear history without merge commit |
