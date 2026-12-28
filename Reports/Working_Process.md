# How I Work (Process and Collaboration)

> Technical artifacts show **what** I can do. This document explains **how** I work
> with requirements, the team, and defects. Those skills are a major part of mid-level QA.

## 1. Requirements and Clarifications

Before test design, I ask questions that are cheaper to resolve now than to fix in code later:

| Situation | Question | Recorded In |
| :--- | :--- | :--- |
| Postal code accepts letters | Is an alphanumeric format allowed (UK postcode)? | BUG-006 |
| Login length | Is there a maximum length and what should happen when exceeded? | TC-05, Not Run |
| Touch targets | Target standard: WCAG 2.5.5 (44 px) or an internal guideline? | BUG-010 |
| Checkout timeout | Expected NFR: 2 s or 5 s? | BUG-008 |

If no answer is available, I leave the requirement as **TBD** instead of inventing the expected behavior.

## 2. Defect Lifecycle

```
New → Triaged → In Progress → Fixed → Verified → Closed
                ↓              ↓
            Not a Bug       Reopened
```

A real example: **BUG-010**.

1. **New.** Measured on 4 profiles: menu 20×20, menu items 41 px, "Add to cart" 34 px.
2. **Triaged.** Severity Minor, Priority Medium: does not block checkout, but makes tapping harder.
3. **In Progress.** Recommendation: enlarge the touch target through invisible padding without changing visual appearance.
4. **Verification.** Three tests marked `xfail(strict=True)`. After the fix they will produce **XPASS**, automatically signaling that the bug has been fixed and xfail can be removed.
5. **Closed.** Only after a green run and screenshot.

## 3. Working with Developers

- Bug reports state not only what is wrong but also the **impact**: data, money, user journey.
- Separate Severity and Priority: how serious it is vs when it should be fixed.
- When a bug could be a requirements characteristic, ask first, then file the defect.
- Attach reproducible evidence: generator seed, logs, screenshot, steps.
- If a defect cannot be reproduced, close it as Not a Bug with evidence rather than leaving it unresolved on the list.

## 4. Automated Test Review

What I check in other people's PRs (and my own):

| Check | Why |
| :--- | :--- |
| No `sleep`; explicit waits used | CI stability |
| Locators resilient to layout changes | Fewer brittle tests |
| Test data independent of execution order | Context isolation |
| Xfail/skip have a reason and issue reference | Avoid meaningless report entries |
| One test — one testable hypothesis | Easier to understand failures |
| No hard-coded secrets or environments | Security |

## 5. Estimation and Prioritization

When estimating new testing, I consider:

1. **Critical path** first because it protects revenue.
2. **Data risk** — calculations, statuses, integrity (SQL often reveals more than the UI).
3. **Scenario frequency** — login and checkout matter more than rarely used admin screens.
4. **Automation cost** — if the scenario changes weekly, start with a manual checklist.

I propose sprint priority as "Blocker → Critical → Major → Minor", but the team and business have the final say.

## 6. Definition of Done for a Test Task

- Test case/checklist updated.
- Automated test green locally and in CI.
- Bug filed or closed with a reason.
- Evidence (log/screenshot) attached.
- Report/metrics updated if the result changed.

## 7. What I Would Do Differently in This Portfolio

Honestly:

- **Too many sections of equal depth.** Next time I would concentrate on 2–3 in-depth flagship cases (e.g., a log incident investigation and a mobile defect), keeping the others shorter.
- **Screenshots came later.** Actual 1920×1080 images should have been captured from the start; they have more impact than additional prose.
- **Four false findings.** It was good to close them with evidence, but the initial observations were overconfident. I now measure or capture a screenshot before reporting a bug.
- **No actual user-facing product.** Everything uses demo environments. Next step: a real-domain task with imperfect requirements and legacy code.

## 8. Related Artifacts

- Process in practice: [`Defect_Analysis.md`](./Defect_Analysis.md), [`Traceability_Matrix.md`](./Traceability_Matrix.md).
- Evidence: [`../13_Evidence/`](../13_Evidence/).
- Live metrics: [`dashboard.html`](./dashboard.html).
