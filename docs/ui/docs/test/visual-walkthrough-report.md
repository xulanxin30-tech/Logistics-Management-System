# Visual Walkthrough Report — Documentation vs. Interface

- **Date:** 2026-11-29
- **Reviewer:** Automated browser walkthrough (headless session)
- **Build reviewed:** `main` @ `5a4565a8d09b07547d79ff049ef1fdd18e750fb3`
- **Documents compared:** `README.md`, `docs/guides/USER_MANUAL.md`, `docs/ui/p2-mockups.md`, `docs/ui/docs/test/test-cases.md`, `docs/ui/docs/test/regression-report-p3.md` and the earlier regression evidence screenshots under `docs/ui/docs/test/evidence/p3-3f8e302/`
- **Environment:** Windows; Node.js 22.22.2; Python 3.13.7; Chromium 159.0.8154.6 (Playwright, headless); desktop viewport 1440 × 900; Vite dev server on `localhost:3000`; Python API on `127.0.0.1:8000`; fresh disposable SQLite file via `LMS_DB_PATH`
- **Screenshots:** [`evidence/visual-walkthrough-2026-11-29/`](evidence/visual-walkthrough-2026-11-29/)

## 1. Verdict

**PARTIAL MATCH.** The documented end-to-end workflows still work — sign in, create a waybill with stock deduction, change status, search/filter, and sign out — but most screen-level descriptions in the current documentation describe the UI **before the 2026-11-22 UI/UX refactor** (PR #25, commit `0ef88f3`/`a22fdbd`). The largest gaps are the Overview dashboard, the post-login landing page, table/filter controls, and waybill-form wording. The earlier regression evidence for commit `3f8e302` remains valid but is no longer a current-UI baseline.

| Severity | Count | Meaning |
| :--- | :---: | :--- |
| High | 3 | Users or testers following the docs are sent to the wrong place, or a documented scope/evidence statement is materially stale |
| Medium | 7 | Visible control, label or capability differs from the documentation; workflows still complete |
| Low | 5 | Cosmetic/chrome differences or underspecified details |
| Consistent | 10 | Documented behaviour confirmed in the live interface |

No product defect blocked the walkthrough. This report recommends documentation updates, not code changes.

## 2. Method

The application was started from a clean checkout of `main` against a new database. The walkthrough used real browser interactions (not just source inspection), in this order:

1. Open `/login`, inspect the form and demo-account hint; submit a wrong password, then `demo` / `demo123`.
2. Inspect the landing page after sign-in, then visit **Overview**, **Orders**, **Waybills**, **Inventory**, and the **Tracking** placeholder.
3. Open **New waybill**, select `TECH-WM-001`, check the stock guard with an over-stock quantity, then submit a valid quantity (2).
4. Open the **View** detail drawer, change the waybill status to **Delivered**, and verify the table/toast.
5. Search by receiver phone number, then sign out via the avatar menu.

## 3. High-severity findings

| ID | Documentation says | Observed on current `main` | Impact / recommendation | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| H1 | Overview is an unfinished placeholder: `USER_MANUAL.md` §1/§7, `README.md` status table ("Out of scope: … dashboard"), `p2-mockups.md` §1 ("Dashboard/settings pages are placeholders"), `test-cases.md` overview ("Admin Dashboard — Planned / Blocked: placeholder page"). | **Overview is a working dashboard**: four KPI cards, "Warehouse stock distribution" bar chart, "Fulfillment status" donut, "Recent shipments" and "Inventory watchlist" lists, Refresh / New waybill / Dispatch actions. | Four documents understate delivered scope. Update those statements to describe the actual dashboard, or mark it as a post-refactor feature with its own test coverage. | [03-after-login.png](evidence/visual-walkthrough-2026-11-29/03-after-login.png) |
| H2 | `regression-report-p3.md` §6 records that only `USER_MANUAL.md` changed after the tested commit `3f8e302` (checked 2026-11-20), and its screenshots show the old dark-themed UI. | PR #25 merged a full UI/UX refactor on 2026-11-22, followed by further UI/demo changes. Current screens differ substantially from `p3-3f8e302` screenshots: light theme, regrouped navigation, new labels, dashboard, detail drawer. | The manual demo evidence no longer represents `main`. Re-run the manual demo flow (TC-005 → TC-002 → TC-003 → TC-004) on the current UI and attach fresh screenshots, or explicitly label the earlier evidence as historical. | This report + [Earlier evidence](evidence/p3-3f8e302/01-invalid-login.png) vs [current login](evidence/visual-walkthrough-2026-11-29/01-login.png) |
| H3 | After signing in, "the **Orders** page opens" (`USER_MANUAL.md` §3 step 4); TC-005 expects `/orders`. | Successful sign-in navigates to `/dashboard` (Overview). The toast says "Welcome back, demo", and the same text is the dashboard heading. | Testers following TC-002/TC-003 start from the wrong page. Update the manual and TC-005 expected result to `/dashboard`, noting that Orders/Waybills are one click away. | [03-after-login.png](evidence/visual-walkthrough-2026-11-29/03-after-login.png) |

## 4. Medium-severity findings

| ID | Documentation says | Observed | Recommendation | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| M1 | Status drop-down with **All statuses / Pending pickup / In transit / Delivered** (`USER_MANUAL.md` §5; TC-002/TC-003 ask to select "All statuses"). | Four clickable filter tabs **All / Pending / In transit / Delivered**, plus clickable KPI cards. There is no "All statuses" control or status drop-down filter. | Rename the documented control to tabs/cards and update test steps; "All" is the default. | [05-waybills.png](evidence/visual-walkthrough-2026-11-29/05-waybills.png) |
| M2 | Table columns: Tracking number, Cargo / SKU / Quantity, Sender → Receiver, Delivery address, Status (`USER_MANUAL.md` §5). | Seven columns: **Tracking no., Cargo & SKU, Sender → Receiver, Delivery address, Activity (Created/Updated), Status, Details**. | Refresh the table description; mention the timestamp and detail columns. | [05-waybills.png](evidence/visual-walkthrough-2026-11-29/05-waybills.png) |
| M3 | "You cannot search by phone number" (`USER_MANUAL.md` §5). | Searching `+852-98765432` returns the seeded shipment; `receiver_phone` is included in the filter. | Document phone search as supported, or remove it from the product if it is unintended. | [17-phone-search.png](evidence/visual-walkthrough-2026-11-29/17-phone-search.png) |
| M4 | "A detail page for each shipment" is unavailable (`USER_MANUAL.md` §7); a "separate detail screen" is proposed (`p2-mockups.md` §1). | Each row has a **View** button opening a right-side drawer with status control, recipient/route, cargo manifest and "Timeline metadata" (created/updated only — **no tracking-event timeline**). | Describe it as a detail drawer, not a separate page, and state that the tracking timeline is still absent. | [15-detail-drawer.png](evidence/visual-walkthrough-2026-11-29/15-detail-drawer.png) |
| M5 | Dialog: **New waybill**, "Stock is deducted when the waybill is created"; labels **SKU / Receiver**; warning **Available stock: 118 — Exceeds available stock**; submit **Create and deduct stock** (`USER_MANUAL.md` §5; TC-002/TC-004). | Dialog: **Create new waybill**, "Inventory stock is atomically deducted upon creation"; labels **Inventory SKU / Receiver name**; warning **Stock: 118 → -3 — Exceeds available stock by 3**; button **Create waybill**. The button is still disabled on over-stock (verified with quantity 121 against stock 118). | Update the manual and test cases to the current wording; keep the old wording only in historical evidence. | [14-waybill-overstock-real.png](evidence/visual-walkthrough-2026-11-29/14-waybill-overstock-real.png) |
| M6 | Inventory: two top boxes (**Items**, **Available stock**) and a four-column table; "you can only look at the stock" (`USER_MANUAL.md` §4). | Four cards (**Total SKUs, Available units, Total valuation, Low stock alerts**), seven columns (**SKU, Item name, Stock level, Status, Unit price, Total value, Action**), All items / Low stock tabs and a **Dispatch** shortcut per row. No add/edit/delete, which remains correct. | Rewrite the Inventory section and note the Dispatch shortcut. | [06-inventory.png](evidence/visual-walkthrough-2026-11-29/06-inventory.png) |
| M7 | `p2-mockups.md` §1 lists "password visibility toggle" as proposed/not implemented; the manual does not mention it. | The sign-in form has an eye icon to show/hide the password and an **Auto-fill** button for the demo credentials. | Mark the toggle and Auto-fill as delivered in the mockup plan and user manual. | [01-login.png](evidence/visual-walkthrough-2026-11-29/01-login.png) |

## 5. Low-severity findings

| ID | Documentation says | Observed | Evidence |
| :--- | :--- | :--- | :--- |
| L1 | Sign-in button label is **Sign in** (`USER_MANUAL.md` §3; TC-005). | Button reads **Sign in to console**. | [01-login.png](evidence/visual-walkthrough-2026-11-29/01-login.png) |
| L2 | Empty-field error: "Enter your username and password" (`USER_MANUAL.md` §6). | Error text is "Enter both your username and password." | [01-login.png](evidence/visual-walkthrough-2026-11-29/01-login.png) |
| L3 | Planned menu items "only show a message saying they are planned for a future version" (`USER_MANUAL.md` §1). | Each planned page is a richer card: "Planned roadmap module", module name/summary, planned capabilities, **Back to Overview** and **Open Waybills** buttons. Functionally still a placeholder. | [07-tracking-placeholder.png](evidence/visual-walkthrough-2026-11-29/07-tracking-placeholder.png) |
| L4 | Manual describes a flat left menu; no mention of grouping or status chrome. | Navigation is grouped into **OPERATIONS** and **PLANNED MODULES** with **Soon** badges; header shows **Live API** and a theme toggle; sidebar footer shows **Hong Kong Hub / Online / Role: Admin**. | [05-waybills.png](evidence/visual-walkthrough-2026-11-29/05-waybills.png) |
| L5 | Historical screenshots are the only committed UI evidence. | They show the pre-refactor dark theme and old labels; they should be cited as historical, not as the current interface. | [Earlier login](evidence/p3-3f8e302/01-invalid-login.png) vs [current login](evidence/visual-walkthrough-2026-11-29/01-login.png) |

## 6. Confirmed matches

The following documented behaviour was reproduced in the live interface:

1. Invalid credentials keep the user on `/login` with an inline error and toast; `demo` / `demo123` signs in (TC-005 core behaviour).
2. Sign-out via the `demo` avatar menu returns to `/login` with a "Signed out" toast (`USER_MANUAL.md` §3).
3. Orders and Waybills display the same shipment rows; the title/description is the only page-level difference (`USER_MANUAL.md` §1/§5).
4. Status options are exactly **Pending pickup** (`pending`), **In transit** (`shipped`), **Delivered** (`delivered`); changing status updates the table and shows "Status updated to Delivered" (`p2-mockups.md` §1; TC-003).
5. Newest shipments sort to the top; Previous / Next pagination and row counts work (`USER_MANUAL.md` §5).
6. Creating a waybill deducts stock once (120 → 118) and the toast shows the tracking number and quantity deducted (`USER_MANUAL.md` §5; TC-002).
7. Over-stock quantities trigger a warning and disable the submit button; the backend guard remains documented in `regression-report-p3.md` (TC-004 UI half).
8. A created waybill contains one SKU; SKU options show item name and remaining stock; tracking numbers follow `HK` + date + sequence (`USER_MANUAL.md` §5).
9. Seeded catalogue and stock values match the manual (`TECH-WM-001` 120, `TECH-KB-002` 45, `TECH-CB-003` 300 in this run; manual quotes the initial 120 mouse stock).
10. Registration, password reset, role pages, tracking timeline UI, dispatch, signature capture, stock-in/out and shipment cancellation remain absent, as the limitations sections state.

## 7. Recommended next steps

1. Update `USER_MANUAL.md` to describe the post-refactor UI: dashboard landing, Overview capabilities, tabs/KPI filters, 7-column table, detail drawer, phone search, Inventory layout and current form wording.
2. Update `README.md` status table and `docs/ui/p2-mockups.md` / `test-cases.md` so the dashboard is no longer called a placeholder or out of scope.
3. Re-execute TC-005 → TC-002 → TC-003 → TC-004 on the current `main` with fresh screenshots, and replace the "only documentation changed since `3f8e302`" statement in `regression-report-p3.md` §6 with the current baseline.
4. Decide whether phone-number search and the detail drawer are intended product features; document them accordingly.
5. Add a mobile-viewport pass (this walkthrough used a 1440 × 900 desktop viewport only).

## 8. Limitations

- This is a documentation/interface consistency review, not a full functional regression or security review; automated suites were not re-run here.
- Only the desktop layout was inspected. Mobile/drawer behaviour at narrow viewports was not covered.
- Observations apply to commit `5a4565a8` with a fresh disposable SQLite database; later changes require a repeat of the affected steps.
