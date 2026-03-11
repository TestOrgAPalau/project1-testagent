You must strictly follow this Analyze-Then-Commit workflow for every code modification. No code is considered complete until it has passed the following SonarQube validation loop:

Read Phase: After any modification or before commit, use the Read tool to load the current state of all relevant source files.

Analysis Phase: For every new or modified file, you must call run_advanced_code_analysis using:

projectKey: <YourProjectKey>

filePath: The project-relative path to the file.

fileContent: The full, updated content of the file.

branchName: The active development branch.

Evaluation & Remediation:

Rule Lookup: For every issue flagged, call show_rule with the specific rule key (e.g., python:S1192).

Mandatory Fixes: You are prohibited from committing code with CRITICAL or HIGH issues. You must implement fixes based on the rule's rationale and recommended guidance immediately.

Verification: After applying fixes, you must re-run the analysis to ensure the issues are resolved and no regressions were introduced.