# PR Review Report Template

---

## PR #{number}: {title}

**Author:** @{author} | **Base:** {base} ← {head} | **CI:** {ci_status_emoji} {ci_status}
**Changes:** +{additions}/-{deletions} across {files_changed} files

### Verdict: {APPROVE | REQUEST_CHANGES | COMMENT}

{if REQUEST_CHANGES:}
### 🚫 Blocking Issues ({count})

#### {issue_number}. {category}: {brief_description}
**File:** `{file_path}`:{line_number}
{detailed_explanation}

**Suggested fix:**
```{language}
{code_suggestion}
```
{/if}

### 💡 Suggestions (non-blocking)

- **{file}:{line}** — {suggestion}

### ✅ What's Good

- {positive_observation_1}
- {positive_observation_2}

### 📋 Checklist

- [{x_or_space}] Logic correctness
- [{x_or_space}] Error handling
- [{x_or_space}] Security (no secrets, no injection)
- [{x_or_space}] Performance (no N+1, bounded loops)
- [{x_or_space}] Tests adequate
- [{x_or_space}] No breaking API changes

---

*Reviewed via mcp-github | {timestamp}*
