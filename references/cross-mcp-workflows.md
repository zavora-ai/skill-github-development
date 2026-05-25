# GitHub Cross-MCP Workflows

## GitHub + Slack: Development Notifications

### PR opened → Notify reviewers
```
GITHUB: create_pull_request(title: "feat: add payment retry logic", ...) → {number: 42}
SLACK: slack_send_message(
  channel: "#code-review",
  text: "🔀 *PR #42 needs review*\n*feat: add payment retry logic* by @engineer\n+150/-30 lines | Base: main\nhttps://github.com/org/repo/pull/42"
)
```

### PR merged → Notify team
```
GITHUB: merge_pull_request(number: 42, method: "squash")
SLACK: slack_send_message(
  channel: "#engineering",
  text: "✅ *PR #42 merged to main*\nfeat: add payment retry logic\nDeployment to staging triggered."
)
```

### Review requested changes → Alert author
```
GITHUB: create_review(number: 42, event: "REQUEST_CHANGES", body: "2 blocking issues")
SLACK: slack_send_message(
  channel: "@pr-author",
  text: "⚠️ Changes requested on PR #42 by @reviewer. 2 blocking issues to address."
)
```

## GitHub + Jira: Issue Linking

### PR references Jira ticket → Update Jira status
```
GITHUB: create_pull_request(title: "fix: resolve PROJ-456 timeout on large exports")
JIRA: jira_transition(issue: "PROJ-456", status: "In Review")
JIRA: jira_add_comment(issue: "PROJ-456", body: "PR opened: https://github.com/org/repo/pull/42")
```

### PR merged → Close Jira ticket
```
GITHUB: merge_pull_request(number: 42)
JIRA: jira_transition(issue: "PROJ-456", status: "Done")
JIRA: jira_add_comment(issue: "PROJ-456", body: "Fixed in PR #42, deployed to staging.")
```

## GitHub + CI/CD: Deployment Coordination

### Verify CI before merge
```
GITHUB: get_pull_request(number: 42) → {ci_status: "success", mergeable: true}
GITHUB: merge_pull_request(number: 42, method: "squash")
CICD: cicd_pipeline_status(branch: "main") → {status: "running", stage: "deploy-staging"}
SLACK: slack_send_message(channel: "#deploys", text: "🚀 PR #42 merged → staging deployment in progress")
```

### CI failed on PR → Notify and diagnose
```
GITHUB: get_pull_request(number: 42) → {ci_status: "failure"}
CICD: cicd_workflow_logs(run_id: "latest", branch: "feat/auth") → {failed_step: "test", error: "..."}
GITHUB: create_review(number: 42, event: "COMMENT", body: "⚠️ CI failing: test step error in `src/auth_test.rs:45`")
```

## GitHub + Security Advisory: Vulnerability Response

### Advisory found → Create issue + PR
```
SECURITY: advisory_search(package: "serde_json") → {cve: "CVE-2025-XXXX", fix: "1.0.133"}
GITHUB: create_issue(
  title: "security: upgrade serde_json to fix CVE-2025-XXXX",
  body: "## Vulnerability\n...\n## Fix\nUpgrade to 1.0.133",
  labels: ["security", "priority:critical"]
)
GITHUB: create_branch(branch: "fix/cve-2025-xxxx")
# After code change:
GITHUB: create_pull_request(title: "fix(deps): upgrade serde_json for CVE-2025-XXXX", head: "fix/cve-2025-xxxx")
```

## GitHub + Code Search: Investigation Workflow

### Find all usages of a deprecated function
```
GITHUB: search_code(query: "old_function_name repo:org/repo")
  → [{path: "src/a.rs", line: 23}, {path: "src/b.rs", line: 45}]
GITHUB: get_file_contents(path: "src/a.rs") → full context
GITHUB: create_issue(
  title: "refactor: replace deprecated old_function_name (4 usages)",
  body: "Found in:\n- src/a.rs:23\n- src/b.rs:45\n- ..."
)
```
