# Bug Report Template

> Copy this file for each new defect.
> Fill in every field; explicitly use `N/A` or `TBD` for empty fields.

---

## `[KEY-ID]` | `[Short problem description]`

| Field | Value |
| :--- | :--- |
| **Key** | BUG-XXX |
| **Summary** | [Brief description of what does not work] |
| **Project** | [Project name] |
| **Issue Type** | Bug |
| **Status** | Open |
| **Resolution** | Unresolved |
| **Severity** | [Blocker / Critical / Major / Minor / Trivial] |
| **Priority** | [Highest / High / Medium / Low] |
| **Affects Version/s** | [Version where the defect reproduces] |
| **Fix Version/s** | [Planned fix version] |
| **Component** | [Module: Login / Cart / Checkout / API / ...] |
| **Labels** | `[label1]`, `[label2]` |
| **Reporter** | QA Engineer |
| **Assignee** | Dev Team / responsible developer |
| **Created / Updated** | [DD.MM.YYYY] |

### Environment

| Parameter | Value |
| :--- | :--- |
| OS | [Windows 11 / macOS 14 / Android 14 ...] |
| Browser / version | [Chrome 120 / Firefox 121 / Safari 17 ...] |
| URL / Endpoint | [https://... or GET /api/v1/...] |
| Build / commit | [1.0.0 / abc1234] |
| User / role | [standard_user / admin / ...] |
| Network | [Wi-Fi 50 Mbps / 4G / offline] |

### Steps to Reproduce

1. [Step 1]
2. [Step 2]
3. [Step 3]
4. [Step N]

### Expected Result

- [What should happen according to requirements]

### Actual Result

- [What actually happens]
- [Error code / message text / HTTP status, if applicable]

### Additional Info

- **Reproducibility:** [consistent (5/5) / intermittent (2/5) / cannot reproduce]
- **Console / Logs:** [Error text from DevTools, Kibana, or server logs]
- **Impact:** [On users / data / money / other modules]
- **Suspected Cause:** [Hypothesis, if any]
- **Related Requirements / Test Cases:** [REQ-XXX, TC-XXX]

### Workaround

- [User workaround] — or `N/A` if none exists.

### Attachments

- Attach a screenshot, video, and log to the actual issue.

### Submission Checklist

- [ ] Short, informative title (≤ 80 characters)
- [ ] Version and environment specified
- [ ] Complete, numbered reproduction steps
- [ ] Expected result differs from actual result
- [ ] Severity and Priority justified (see the matrix in `Bug_Reports.md`)
- [ ] Screenshots/logs/video attached
- [ ] Confirmed the bug has not already been reported (keyword search)
- [ ] Workaround or its absence specified
