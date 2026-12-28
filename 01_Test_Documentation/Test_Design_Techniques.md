# Test Design Techniques

> Practical application of classic test design techniques to the demo application.
> Each technique includes an example and a reference to a specific test case.

## 1. Equivalence Partitioning

The idea is to divide input data into classes within which the system behaves identically. Test one representative of each class.

### Example: The Login Form's "Username" Field

| Class | Example Value | Expected Behavior |
| :--- | :--- | :--- |
| Valid registered user | `standard_user` | Successful login |
| Locked user | `locked_out_user` | Lockout message |
| Nonexistent user | `unknown_user` | Username/password mismatch error |
| Empty string | `` | "Username is required" error |
| Special characters | `<script>alert(1)</script>` | Treated as text, not executed |

### Example: The "Postal Code" Field

| Class | Example | Expected Behavior |
| :--- | :--- | :--- |
| Valid numeric postal code | `101000` | Form accepts the value |
| Empty value | `` | "Postal Code is required" error |
| Non-numeric value | `abc` | Validation error expected (see BUG-006) |
| Value with whitespace | ` 101000 ` | Clarify requirement: is it trimmed? |

Related test cases: TC-01–TC-04, TC-10, TC-11.

---

## 2. Boundary Value Analysis

The idea is that defects often occur at the boundaries of the valid range. Test the minimum, minimum+1, maximum, maximum-1, and values outside the range.

### Example: Length of the "Username" Field

| Point | Value | Expected Result |
| :--- | :--- | :--- |
| min | 1 character | Accepted |
| min + 1 | 2 characters | Accepted |
| typical | `standard_user` (14) | Accepted |
| max | 254 characters | Accepted (if the requirement permits it) |
| max + 1 | 255 characters | Correct error/truncation; no crash |

### Example: Tax Calculation

| Value | Expected Total (price × 1.08) |
| :--- | :--- |
| $0.01 (minimum) | $0.01 (rounding) |
| $29.99 | $32.39 |
| $49.99 | $53.99 |
| $999.99 | $1,079.99 |

Related test cases: TC-05, TC-12.

---

## 3. Pairwise Testing (All-Pairs)

The idea is that most defects arise from interactions between two parameters, so there is no need to test every possible combination (which grows exponentially).

### Example: Checkout Form (3 Parameters, 3 Values Each)

Parameters:

- **First Name:** valid / empty / with whitespace
- **Last Name:** valid / empty / special characters
- **Postal Code:** valid / empty / non-numeric

Exhaustive testing = 3³ = 27 combinations. Pairwise set (covers all pairs):

| # | First Name | Last Name | Postal Code |
| :--- | :--- | :--- | :--- |
| 1 | valid | valid | valid |
| 2 | valid | empty | empty |
| 3 | valid | special characters | non-numeric |
| 4 | empty | valid | empty |
| 5 | empty | empty | non-numeric |
| 6 | with whitespace | special characters | valid |

6 tests instead of 27 while retaining pair coverage.

---

## 4. Decision Table

The idea is to describe combinations of conditions and their corresponding actions. It works well for validation rules and business logic.

### Example: Login

| Condition | R1 | R2 | R3 | R4 | R5 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Username entered | Yes | Yes | Yes | No | Yes |
| Password entered | Yes | Yes | Yes | Yes | No |
| User locked | No | No | Yes | — | — |
| Credentials match | Yes | No | Yes | — | — |
| **Action** | | | | | |
| Allow access to catalog | ✅ | ❌ | ❌ | ❌ | ❌ |
| "Username is required" | | | | ✅ | |
| "Password is required" | | | | | ✅ |
| "This user has been locked out" | | | ✅ | | |
| "Username and password do not match" | | ✅ | | | |

Related test cases: TC-01–TC-04.

---

## 5. State Transition Testing

The idea is to verify valid transitions between an object's states and check invalid transitions.

### Example: Order Lifecycle

```
    [New] ──payment──> [Paid] ──shipping──> [Shipped]
      │                  │
      │ cancellation     │ refund
      ↓                  ↓
 [Cancelled]        [Refunded]
```

| # | From State | Event | To State | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | New | Successful payment | Paid | Status updated; order appears among paid orders |
| 2 | Paid | Shipping | Shipped | Status updated |
| 3 | New | Cancellation | Cancelled | Order cancelled |
| 4 | Paid | Refund | Refunded | Money refunded; status updated |
| 5 | Cancelled | Payment (invalid) | — | Transition blocked |

In the demo application, order statuses cannot be changed through the UI, so the checks are performed at the SQL level (see `04_SQL/Queries.sql`: queries for mismatches between statuses and payments).

---

## 6. Cause-Effect Graphing

The idea is to build a graph of logical relationships between conditions (causes) and results (effects), then turn it into a decision table.

### Example: Cart Error Display

- **Cause A:** cart is empty.
- **Cause B:** user is authenticated.
- **Effect X:** "Your cart is empty" is displayed.
- **Effect Y:** "Checkout" is available.

| A | B | X | Y |
| :---: | :---: | :---: | :---: |
| Yes | Yes | ✅ | ❌ (or available but leads to an empty form — clarify) |
| Yes | No | ❌ (redirect to login) | ❌ |
| No | Yes | ❌ | ✅ |

---

## 7. Exploratory Testing

The idea is structured investigation without scripted scenarios, with findings documented.

### Heuristics for the Demo Application (Simplified SFDCPOTI)

| Letter | Heuristic | Example Check |
| :--- | :--- | :--- |
| **S** | Structure | Are all pages/buttons accessible? Are there any broken links? |
| **F** | Function | Does a button do exactly what it promises? |
| **D** | Data | Boundary and invalid values in forms |
| **C** | Configuration | Different browsers/viewports |
| **P** | Platform | Windows vs macOS, desktop vs mobile |
| **I** | Interoperability | Cart ↔ checkout ↔ reset state |

**Exploratory test results** are documented as bug reports (`02_Bug_Reports`) or checklist clarifications.

---

## Summary: Where Each Technique Is Used

| Technique | Where Applied |
| :--- | :--- |
| Equivalence partitioning | TC-01–TC-04, TC-10, TC-11 |
| Boundary values | TC-05, TC-12 |
| Pairwise testing | Checkout form (table above) |
| Decision table | Login (table above) |
| State transitions | Order statuses (SQL checks) |
| Cause-effect | Cart / error messages |
| Exploratory | BUG-004, BUG-005, BUG-007, BUG-009 |

## Why I Chose These Techniques

Rather than describing every available method, I chose the techniques that actually proved useful
for the demo application and recorded where each produced results:

- **Equivalence partitioning** — the cheapest way to reduce infinite potential inputs to 5–6 representative checks. For the login form, this immediately produced 4 bugs/clarifications.
- **Boundary values** — used only where numbers or lengths matter (username, price, tax). BVA makes little sense for text fields without limits.
- **Pairwise** — chosen specifically for checkout: three fields with three values generate 27 combinations, while 6 cover the pairs. Substantial time savings with the same pair coverage.
- **Decision table** — the clearest way to show why "empty username" and "incorrect password" are different errors.
- **State transitions** — more useful in SQL than in the UI: order statuses cannot be changed through the demo interface, but discrepancies are visible directly in the database.

What I would add to a real project: typing tests for masked forms and pairwise screenshot comparison for visual regression. The demo application has no stable baseline for these, so I limited the scope to manual responsive checks.

> If a technique neither found a defect nor clarified a requirement, I did not document it.
