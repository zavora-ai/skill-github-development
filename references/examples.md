# GitHub Skill Examples

## Example 1: "Review PR #42"

**User says:** "Review the latest PR on our auth service"

**Skill routes to:** WORKFLOW 1 (PR Code Review)

**Tool calls:**
```
1. list_pull_requests(owner: "zavora-ai", repo: "auth-service", state: "open")
   → [{number: 42, title: "feat(auth): add OAuth2 support", author: "engineer"}]

2. get_pull_request(owner: "zavora-ai", repo: "auth-service", number: 42)
   → {additions: 150, deletions: 30, ci_status: "success", mergeable: true, base: "main"}

3. get_pr_diff(owner: "zavora-ai", repo: "auth-service", number: 42)
   → Unified diff showing changes to src/oauth.rs, src/middleware.rs, tests/oauth_test.rs

4. create_review(
     owner: "zavora-ai", repo: "auth-service", number: 42,
     event: "REQUEST_CHANGES",
     body: "Good implementation overall. 2 issues to address before merge.",
     comments: [
       {path: "src/oauth.rs", line: 67, body: "🔒 Token is stored in plain text. Use encrypted storage or mark as sensitive."},
       {path: "src/middleware.rs", line: 23, body: "Missing timeout on HTTP client — could hang indefinitely on slow IdP responses. Add `timeout(Duration::from_secs(10))`."}
     ]
   )
```

**Response:**
```
## PR #42 Review: feat(auth): add OAuth2 support

**Author:** @engineer | **CI:** ✅ Passing | **+150/-30**

### Verdict: REQUEST CHANGES (2 blocking issues)

#### 🔒 Security: Token stored in plain text
**File:** src/oauth.rs:67
Token is stored without encryption. Use encrypted storage or mark as sensitive field.

#### ⚡ Reliability: Missing HTTP timeout
**File:** src/middleware.rs:23
No timeout on the HTTP client calling the IdP. Could hang indefinitely. Add `timeout(Duration::from_secs(10))`.

### What's Good
- Clean separation of OAuth flow from existing auth
- Good test coverage for happy path
- Proper error types with context

### Suggestion (non-blocking)
- Consider adding a refresh token rotation test
```

## Example 2: "Create an issue for the auth bug"

**User says:** "The auth service crashes when the token header is empty. Create a bug issue."

**Skill routes to:** WORKFLOW 2 (Issue Management)

**Tool calls:**
```
1. create_issue(
     owner: "zavora-ai",
     repo: "auth-service",
     title: "fix: panic in auth middleware when Bearer token is empty",
     body: "## Description\nAuth middleware panics when `Authorization: Bearer ` header is present but token value is empty string.\n\n## Steps to Reproduce\n1. Send any request with header `Authorization: Bearer `\n2. Server panics with null pointer at middleware.rs:23\n\n## Expected Behavior\nReturn 401 Unauthorized with error message\n\n## Actual Behavior\nServer panic → 500 Internal Server Error\n\n## Impact\nAny client sending malformed auth header crashes the service.\n\n## Suggested Fix\nAdd empty-string check before token validation.",
     labels: ["bug", "priority:critical", "auth"]
   )
   → {number: 43, url: "https://github.com/zavora-ai/auth-service/issues/43"}
```

**Response:**
```
✅ Issue created: #43 — fix: panic in auth middleware when Bearer token is empty

Labels: bug, priority:critical, auth
URL: https://github.com/zavora-ai/auth-service/issues/43

Would you like me to:
1. Create a branch and PR to fix this?
2. Assign it to someone?
3. Link it to the OAuth PR #42?
```

## Example 3: "What PRs are open on the billing repo?"

**User says:** "Show me open PRs on billing-service"

**Tool calls:**
```
1. list_pull_requests(owner: "zavora-ai", repo: "billing-service", state: "open")
   → [
       {number: 15, title: "feat: add retry logic for failed charges", author: "dev1", ci: "success", age: "2 days"},
       {number: 14, title: "fix: currency rounding on invoices", author: "dev2", ci: "failure", age: "5 days"},
       {number: 12, title: "chore: upgrade stripe SDK", author: "bot", ci: "success", age: "8 days"}
     ]
```

**Response:**
```
## Open PRs: billing-service (3)

| # | Title | Author | CI | Age |
|---|-------|--------|----|----|
| #15 | feat: add retry logic for failed charges | @dev1 | ✅ | 2 days |
| #14 | fix: currency rounding on invoices | @dev2 | ❌ | 5 days |
| #12 | chore: upgrade stripe SDK | @bot | ✅ | 8 days |

**Attention needed:**
- #14 has failing CI (5 days old) — may be stale
- #12 is 8 days old with passing CI — ready to merge?

Want me to review any of these?
```

## Example 4: "Find where we handle payment webhooks"

**User says:** "Where do we handle Stripe webhooks in the codebase?"

**Skill routes to:** WORKFLOW 5 (Code Search)

**Tool calls:**
```
1. search_code(query: "stripe webhook handler repo:zavora-ai/billing-service")
   → [{path: "src/webhooks/stripe.rs", matches: ["pub async fn handle_stripe_webhook"]}]

2. get_file_contents(owner: "zavora-ai", repo: "billing-service", path: "src/webhooks/stripe.rs")
   → Full file content (85 lines)
```

**Response:**
```
## Found: Stripe webhook handler

**File:** `src/webhooks/stripe.rs` (85 lines)

```rust
// Line 12-45: Main handler
pub async fn handle_stripe_webhook(payload: Bytes, signature: &str) -> Result<()> {
    let event = verify_signature(payload, signature)?;
    match event.event_type {
        "payment_intent.succeeded" => handle_payment_success(event).await,
        "payment_intent.failed" => handle_payment_failure(event).await,
        "invoice.paid" => handle_invoice_paid(event).await,
        _ => Ok(()) // Unhandled events silently ignored
    }
}
```

**Related files:**
- `src/webhooks/mod.rs` — webhook router
- `src/handlers/payment.rs` — payment success/failure logic
- `tests/webhook_test.rs` — integration tests
```
