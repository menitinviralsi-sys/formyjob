# R03C.2 Accessibility and Color Review

**Status:** PROPOSED FIXES — NO WEBSITE CSS OR JAVASCRIPT MODIFIED

## Palette review

| Pair / use | Foreground | Background | Contrast | WCAG 2.2 result |
|---|---|---|---:|---|
| Primary text / surface | `#14233B` | `#FFFFFF` | 15.75:1 | PASS normal and large |
| Primary text / background | `#14233B` | `#F7F9FC` | 14.93:1 | PASS normal and large |
| Secondary text / surface | `#5E6B7E` | `#FFFFFF` | 5.41:1 | PASS normal |
| Secondary text / background | `#5E6B7E` | `#F7F9FC` | 5.13:1 | PASS normal |
| Existing card index | `#64748B` | `#F4F7FB` | 4.43:1 | FAIL normal text |
| Candidate card index | `#5E6B7E` | `#F4F7FB` | 5.04:1 | PASS normal |
| Existing interactive blue | `#2F6FED` | `#FFFFFF` | 4.55:1 | PASS normal text |
| Candidate solid primary button | `#245EC7` | `#FFFFFF` | 6.00:1 | PASS normal text |
| Candidate focus ring / white | `#1D4EAA` | `#FFFFFF` | 7.71:1 | PASS non-text |
| Candidate focus ring / light surface | `#1D4EAA` | `#F4F7FB` | 7.18:1 | PASS non-text |
| Candidate focus ring / navy | `#78A4FF` | `#0B1F3A` | 6.73:1 | PASS non-text |
| Success text/badge | `#168664` | `#FFFFFF` | 4.54:1 | PASS normal text |
| Existing warning text/badge | `#B56A05` | `#FFFFFF` | 4.18:1 | FAIL normal text |
| Candidate warning text/badge | `#945200` | `#FFFFFF` | 6.06:1 | PASS normal text |
| Error text/badge | `#C43D4B` | `#FFFFFF` | 5.10:1 | PASS normal |
| Info text/badge | `#2867C7` | `#FFFFFF` | 5.45:1 | PASS normal |
| Cyan accent | `#35C6B5` | `#0B1F3A` | 7.78:1 | PASS as accent on navy |

## R03C.0 defect fixes

| ID | Proposed fix | Required test |
|---|---|---|
| A11Y-01 | Replace `#5B9DFF` focus with `#1D4EAA` on light and white surfaces. Use a 3 px outline plus offset. | Calculate 4 pixels around interactive controls on white. |
| A11Y-02 | Use `#1D4EAA` on `#F4F7FB`; never use the pale existing ring. | Verify every link, button, card, and nav control focus state. |
| A11Y-03 | Remove the primary-button gradient or replace it with a solid `#245EC7` with white text. | Calculate normal-text contrast at every stop and hover state. |
| A11Y-04 | Change the 11 px card index from `#64748B` to `#5E6B7E` or an equivalently darker token. | Validate 11 px text on `#F4F7FB`, `#FFFFFF`, and hover surfaces. |
| A11Y-05 | Do not add the `js` class in a way that makes content unavailable if `main.js` fails. Reveal items should remain visible by default; enhancement JS may add a state class before observer setup or reveal content only after successful setup. | Run no-JS, blocked-JS, and delayed-JS tests; all 13 reveal items must be visible. |

## Additional implementation requirements

- Preserve reduced-motion behavior.
- Preserve forced-colors behavior.
- Keep focus visible outside rounded-card overflow.
- Do not rely on color alone for success, warning, error, or status.
- Re-run contrast checks for hover, active, disabled, and focus states.
- Add 44 px minimum primary button touch targets where practical.
- Re-run browser accessibility-tree and screen-reader review before implementation approval.
