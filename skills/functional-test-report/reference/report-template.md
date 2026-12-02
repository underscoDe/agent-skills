# Report template (condensed format)

Write the report in the report language (see `SKILL.md`). The fixed wording below (section titles, verdicts, "Evidence:") is translated into that language, or taken from the config if it gives it.

If the project config points to a reference report, read it before writing, for tone and length.

No filler: each sentence gives an observed fact, a verdict or a piece of evidence. No tables, no checkboxes, no command blocks. Identifiers, endpoints and file names in backticks, which also avoids accidental mentions on the forge.

An empty section is removed. The only exception: "Anomalies" is always present ("Front end: nothing to report.").

---

## Test report: ticket #<number> – <short title>

Role <role>, account "<test account>". <Data type> "<name>" (`<identifier>`), with status `<starting status>`, <starting state in a few words>. <Supporting data: "<name>", "<name>".>

<The header stops there: no date, environment, branch, commit or local changes.>

### Scenarios

#### <N>. <Short title>

<Two to four sentences: what was done and what was observed. An HTTP code or an API message only if it proves something, for example "rejected (`409`, translated message)".> Passed. Evidence: `<file1.jpg>`, `<file2.jpg>`<, `<video.mp4>`>.

<Verdict: "Passed.", "Failed." or "Not tested.". A tool limitation only appears in the report if it prevented a check: the scenario is then "Not tested", with the reason in one sentence. With no evidence, leave out "Evidence:".>

### Anomalies

Front end: <nothing to report. | one line per anomaly>

Backend, <severity>:
- <one line per anomaly; reproduction steps only if they are not obvious; evidence cited if any>.

<Severities: blocker, major, minor. Group anomalies by origin (front end, backend), then by severity.>

### Data changed

<One or two sentences: data whose state changed, data back to its initial state, data that can no longer be used for this test.>

---

## Fictional example

## Test report: ticket #128 – Order cancellation

Role customer, account "Test Customer1". Order "ORD-1042" (`7f3c9a2e`), with status `preparing`, three items.

### Scenarios

#### 1. Cancellation with a reason

"Cancel order" opens a dialog whose "Confirm" button stays disabled while the reason is empty. After confirming, the order becomes "Cancelled" and the refund shows in the history. Passed. Evidence: `128-cancellation-01-empty-reason.jpg`, `128-cancellation-02-order-cancelled.jpg`, `128-cancellation-video.mp4`.

#### 2. Cancelling a shipped order

A cancellation forced through the API on a shipped order is rejected (`409`, translated message) and the order stays "Shipped". Passed.

### Anomalies

Front end: nothing to report.

Backend, minor:
- the OpenAPI documentation of `POST /orders/{id}/cancel/` does not mention the `409`.

### Data changed

`ORD-1042` is now cancelled and can no longer be used for this test.
