# TokenHoloFold for n8n

Check whether the files in a registered software release still match the approved file list. The TokenHoloFold service verifies the files and their current access permission. The connector makes API requests to that service and returns the results to your workflow.

## Connect a trial

Ask the [BBF evaluation team](https://beyondbruteforce.com/tokenholofold/evaluate/) for a service address, a trial key and the names of the releases registered to your trial. During the private evaluation BBF can demonstrate the service on a supervised Mac. Independent remote access requires an operator-provided HTTPS endpoint.

Create a **TokenHoloFold API** credential in n8n. Set **Service Origin** to the address supplied by your operator and paste the key into **Trial Key**. A local operator running n8n and TokenHoloFold on the same machine and network namespace can use `http://127.0.0.1:8764`. Each container has its own loopback address. The credential test reads the trial statement.

## Check a release

1. Add **TokenHoloFold**, select **Check Release**, and choose your credential.
2. Enter the registered **Source Name** and a unique **Job ID**. Give a retry the same ID and source to recover the original result while access permits it. Reusing an ID with a different source produces a conflict.
3. Execute the step. For a released report, inspect `report.status`, `report.checked`, `report.changed`, `report.missing` and `report.unreadable`. A permitted result also carries proof identifiers. A withdrawn source returns `released: false` and withholds its report. Revoking the trial key returns HTTP 403.
4. In an automation that approves a release, continue only when `released` is true and `report.status` is `PASS`. Route other outcomes for review.

An authorised check with `report.status` set to `FAIL` is a completed comparison. It identifies the changed or missing files. The current operation checks declared files. Register a new release name when you want to evaluate a different snapshot.

## Read a trial statement

Select **Get Trial Statement**. The response gives the completed check count, limit, hosted model calls, trial dates and fee. The private pilot includes seven days and up to 50 distinct checks. A held check counts towards the allowance. A customer savings value of `null` means a matched customer baseline has yet to be measured.

## Try the example

Import [the sample workflow](examples/release-checks.json). Select your TokenHoloFold credential on all four BBF steps. With the three operator-provided demonstration sources, the workflow checks an original release, checks a revised release, requests a withdrawn source and reads the trial statement. The example contains no credential.

## Access and licence

The MIT licence in this repository covers the n8n connector. BBF operates the TokenHoloFold service separately.

## Develop

Use Node.js 24 and npm. Run `npm ci --ignore-scripts`, `npm run lint` and `npm run build` to produce the connector in `dist/`.
