# ASTRO-USA · Stage 28 mission training

Open [Training](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#training) in the public explorer. Each role has five topics with three multiple-choice questions per topic, plus a four-decision final scenario. Each question has one correct answer. The learner can open the existing project material from the answer review and return to the same question.

| Track | Topics | Final mission |
| --- | --- | --- |
| [Habitat crew](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#training/crew) | Mission and layout, daily routine, meals, resource loops and reporting | The west farm goes offline on day 18. Reconcile the current pantry and resource needs with a full-period comparison. |
| [Mission Control](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#training/ground) | Watch staffing, telemetry, camera coverage, communication and handover | A visitor and a delivery are on the roster at shift change. A ground sample is stale and the apron view drops. |
| [SEARCH students](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#training/build) | Drawing control, interfaces, safe work boundaries, test evidence and maintenance | Review upper brush registration, a proposed deck change and the evidence needed before ordering. |

## How to use the tracks

1. Select **Start training** to open the first unanswered topic, or **View topics** to choose the order.
2. Read the brief, select one answer and press **Check answer**. Native radio buttons support keyboard use. Read the feedback for all three choices. The review links lead to project pages, evidence files and the relevant energy-control references.
3. Use **Retry missed** on the track or results page to revisit only missed decisions. The order of the choices changes between attempts. An answer earns mastery on its first correct submission. A track unlocks its final scenario when the learner has answered all 15 topic questions correctly, including retries.
4. Answer all four mission questions correctly to complete the track. The round result measures the questions answered in that round. Cumulative mastery counts each concept once. Completed topics and scenarios are available for unscored practice.
5. **Export progress (CSV)** downloads the 57 concept records, attempts and status. This export does not contain learner names or verify identity. On a shared device, use separate browser profiles for individual records. The reset disclosure requires a second action and clears only the selected track.

All activities are simulated. The Zucrow plot remains hypothetical, unconfirmed and unsecured. Course completion grants no permission to work on hardware, perform a pressure test, start human research or enter the proposed site. Keep supervised demonstrations, professional reviews, formal training and authorizations in the responsible program’s own records.

## Implementation

- `website/training-content.js` holds the briefs, questions, per-choice explanations and references. The first authored choice is the key. The renderer varies its displayed position by concept, role and scored attempt.
- `website/training-engine.js` holds progression, persistence and CSV export. Each local storage entry under `astro-usa.training.v1.` contains only an attempt count and a success flag for one stable role and concept ID. The application never sends this record to a server. If storage is unavailable the current page keeps it in memory and displays a notice. Unsubmitted selections are discarded. Reloading a topic revisits the remaining decisions, including any misses.
- `website/training28.js` and `website/training28.css` present the role selector, topics, question review and results. The crew diagram uses the Stage 27 M23 room positions. Changes to the order of choices do not require new IDs. Give a materially changed concept a new ID and review its prerequisites.
- The training routes use `#training/<role>/<topic>`. The special routes `retry` and `final` also check eligibility when opened directly. This is a browser-based learning aid. It cannot serve as a secure exam or a signed training record.
- Keep the Stage 22 operations checklist and Stage 27 geometry, resource and power tables synchronized with the questions. Verify site-specific decisions against the current evidence register. For the maintenance boundary, review [Purdue EHS](https://www.purdue.edu/operations/ehs/training/loto/) and [OSHA’s energy control standard](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147) with the responsible lead before revising the material.

## Verification

Use Node.js 20 or later from the repository root. No dependencies or remote calls are needed for the checks.

```sh
node tools/training/check.cjs
node tools/website/check.cjs
node tools/website/check-mission.cjs
```

The training test exercises all 171 choices, lock conditions, retry isolation, persistence across reloads, invalid and unavailable storage, practice, scoped resets, report rows and project values. In the browser, verify a deliberate miss, a reload during retry, a correct retry, topic completion, the final mission and CSV download. Check the main navigation, both other tracks and the next entry in the work plan.
