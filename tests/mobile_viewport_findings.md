# Mobile viewport findings — 390 × 844 iPhone Safari-like emulation

## Environment

- Local beta branch: `feature/mobile-safari-beta`
- Viewport: 390 × 844 CSS pixels, device scale factor 3
- User agent: iPhone Safari 17-style string
- Test date: 2026-08-26

## Verified

| Check | Result |
|---|---|
| Document horizontal overflow | Pass — `documentElement.scrollWidth` and `body.scrollWidth` both equal 390 px |
| Main content geometry | Pass — mobile main block begins at x=40 px and is 350 px wide, leaving room for Streamlit’s collapsed-sidebar handle |
| Filter sidebar behavior | Pass — sidebar is off canvas at x=-300 px; it does not occupy the reading width by default |
| KPI layout | Pass — KPIs wrap into a readable narrow-screen vertical/two-up treatment instead of desktop-width compression |
| Section navigation | Pass — navigator is touch-scrollable horizontally; visible labels remain readable |
| Search heading and text field | Pass — left edge is no longer obscured by the collapsed sidebar rail; search field fits the content width |

## Follow-up checks

- Verify chart, pivot, and tracker views with the same iPhone emulation after the initial CSS pass.
- Confirm searchable tables retain horizontal touch scrolling and record cards remain readable below the first viewport.

## Screenshot artifact

`mobile_safari_390x844.png` in the repository root was generated from this test and is intentionally not part of the production app.

## Interactive Charts verification

After adding the collapsed-sidebar-content rule, the iPhone-style Interactive Charts view no longer shows a partial BACH logo or filter controls along the left rail. The visible 40 px gutter contains only the Streamlit sidebar trigger. The main content begins at 40 px, has a 350 px rendered width, and the document remains exactly 390 px wide with no horizontal page overflow. The chart navigator is horizontally touch-scrollable, and the active section label remains readable.

## Pivot and tracker verification

- **Pivot Table:** verified visually at 390 px. The header, explanatory text, and first selector fit cleanly in the main content gutter. The document remains 390 px wide with no horizontal page overflow.
- **Listening Tracker:** the first automated capture was inconclusive: it showed a mostly blank page / partially shifted navigator even though the document dimensions remained bounded. This appears to be a navigation timing issue in the automated capture routine rather than a confirmed application layout failure, and requires a focused fresh-browser retest before beta release.

## 430 px iPhone verification

At 430 × 932 CSS pixels, the Search & Detail view retains a 390 px main content block with a 40 px safe gutter for the collapsed filters. The document and all checked scroll containers remain exactly viewport-width; no horizontal page overflow was recorded. The compact section selector, search field, and stacked filter/sort controls are readable and have finger-sized controls.

## Final mobile navigation outcome

The horizontal radio-tab strip was replaced with a compact full-width section selector. This eliminates the Safari focus-driven horizontal shift that appeared when opening later sections. Direct test links such as `?section=tracker`, `?section=charts`, `?section=pivot`, and `?section=cross` now open the corresponding analytical view directly and also provide reliable beta-test URLs.

## Option 2 mobile search update

The revised Search & Detail interface was rendered at 390 × 844 CSS pixels after the mobile UI package was applied. The main content begins at x=40 px and is 350 px wide, preserving a safe gutter for the collapsed filter control. All measured page and container widths equal the 390 px viewport, with no horizontal overflow or focus-induced sideways shift. The initial mobile view now presents a collapsed catalog summary, a single clear search field, compact Search in / Sort by controls, one Search catalog action, a compact result-list mode, and grouped record-detail sections.

## Exact BWV and Apple preview verification

After the cache-version invalidation and source reload, the rendered Search & Detail interface was tested with `BWV 18` in All fields mode. It returned exactly one work—BWV 18, Gleichwie der Regen und Schnee vom Himmel fällt—rather than the earlier 22 substring matches such as BWV 118 and BWV 180. The preview card showed the exact labeled recording `Gleichwie der Regen und Schnee vom Himmel fällt, BWV 18: Sinfonia` and displayed the badge `Exact BWV match · BWV 18`; it no longer displayed the unrelated Goldberg Variations, BWV 988.

The refreshed local interface subsequently returned one BWV 18 record on a repeated search and displayed the in-session cache indicator without altering that exact result. Its validated Apple preview source reached media readyState 4 and playback advanced from 0.000 s to 1.154 s during the browser check. This confirms that the strict-match card remains playable and that cache reuse does not restore the pre-fix incorrect match set.

## Public beta deployment check

At 07:53 UTC-equivalent sandbox time, the public beta URL loaded successfully but still displayed the pre-update Search & Detail interface rather than the submitted mobile form and compact default result list. This indicates that Streamlit Community Cloud had not yet applied the latest branch commit or that its deployment configuration requires confirmation. The local beta and committed branch contain the validated update.

A hard refresh of the public beta after the branch update initially displayed Streamlit's loading screen without an application error. This is consistent with an in-progress container restart; deployment verification remains pending until the app finishes loading.

The Streamlit Community Cloud dashboard is not authenticated in this browser session, so the beta app’s configured GitHub branch cannot be inspected or corrected automatically. The public beta currently appears to serve a pre-update version despite the GitHub beta branch being confirmed at commit 4723b22963dc5812b62a77e6d7fe17dc5829d53b.
