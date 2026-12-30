# Wave J-4 — line-by-line audit (main 367c760)

Date: 2026-12-31 (Cairo)
Scope: static audit only; no hardware commands and no changes to measurement/safety logic.

## Checks performed

- Parsed all 4,699,071 bytes of `index.html`.
- 496 literal `id` attributes were found.
- Eight repeated ids were identified inside mutually exclusive template branches (`cfgDepth`, `cfgTon`, `cfgMapOp`, `gmOAuthClientIdInp`, `gmAccEmail`, `gmAccName`, `gmDriveFolderInp`, plus the generated `${id}` placeholder). They are not simultaneously mounted; this remains a Chromium DOM smoke item.
- 167 event-listener registrations were counted. Direct `getElementById(...).addEventListener` calls were not found; generated controls are guarded before binding.
- Six `throw new Error` sites are validation/guard paths, not unhandled startup throws.
- OSK is created lazily and already checks for an existing panel before mounting. Escape-close, dialog semantics, and localized labels are tracked by Wave J-2 (`chatgpt/fix-osk-a11y`).

## Result

No independently confirmed application defect was safe to patch from static inspection alone. The repeated template ids and OSK behavior require Chromium execution at phone and desktop widths. This branch records the audit and requests that the full Chromium matrix be run on the same `367c760` base before any release decision.
