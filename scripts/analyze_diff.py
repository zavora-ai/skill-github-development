#!/usr/bin/env python3
"""
PR Diff Analyzer
Parses unified diff and extracts statistics + potential issues.
Usage: python analyze_diff.py < diff.patch
       python analyze_diff.py '{"diff": "..."}'
"""
import json
import re
import sys

SECURITY_PATTERNS = [
    (r'(?i)(password|secret|token|api_key)\s*=\s*["\'][^"\']+["\']', "Hardcoded secret detected"),
    (r'(?i)TODO.*hack|FIXME.*security', "Security TODO/FIXME"),
    (r'unsafe\s*\{', "Unsafe block (Rust) — verify necessity"),
    (r'eval\(', "eval() usage — potential injection risk"),
    (r'exec\(', "exec() usage — potential injection risk"),
    (r'\.unwrap\(\)', "unwrap() — may panic on None/Err"),
]

QUALITY_PATTERNS = [
    (r'println!\(|print\(|console\.log\(', "Debug print statement left in code"),
    (r'#\[allow\(dead_code\)\]|#\[allow\(unused', "Suppressed warning — verify intentional"),
    (r'\.clone\(\).*\.clone\(\)', "Multiple clones on same line — performance concern"),
]

def analyze_diff(diff_text: str) -> dict:
    result = {
        "files_changed": [],
        "total_additions": 0,
        "total_deletions": 0,
        "security_flags": [],
        "quality_flags": [],
        "large_files": [],
    }

    current_file = None
    additions = 0
    deletions = 0

    for line in diff_text.split("\n"):
        # New file in diff
        if line.startswith("+++ b/"):
            if current_file:
                result["files_changed"].append({"path": current_file, "additions": additions, "deletions": deletions})
                if additions > 200:
                    result["large_files"].append({"path": current_file, "additions": additions})
            current_file = line[6:]
            additions = 0
            deletions = 0
        elif line.startswith("+") and not line.startswith("+++"):
            additions += 1
            result["total_additions"] += 1
            # Check patterns on added lines
            for pattern, message in SECURITY_PATTERNS:
                if re.search(pattern, line):
                    result["security_flags"].append({"file": current_file, "line_content": line[1:].strip(), "issue": message})
            for pattern, message in QUALITY_PATTERNS:
                if re.search(pattern, line):
                    result["quality_flags"].append({"file": current_file, "line_content": line[1:].strip(), "issue": message})
        elif line.startswith("-") and not line.startswith("---"):
            deletions += 1
            result["total_deletions"] += 1

    if current_file:
        result["files_changed"].append({"path": current_file, "additions": additions, "deletions": deletions})
        if additions > 200:
            result["large_files"].append({"path": current_file, "additions": additions})

    result["file_count"] = len(result["files_changed"])
    result["risk_level"] = "high" if result["security_flags"] else ("medium" if result["large_files"] else "low")

    return result

if __name__ == "__main__":
    if len(sys.argv) > 1:
        data = json.loads(sys.argv[1])
        diff_text = data.get("diff", "")
    else:
        diff_text = sys.stdin.read()

    print(json.dumps(analyze_diff(diff_text), indent=2))
