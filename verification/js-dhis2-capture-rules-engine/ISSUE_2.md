# Draft issue 2 (not filed)

**Target:** DHIS2 Jira, project DHIS2 (https://dhis2.atlassian.net/jira/software/c/projects/DHIS2/issues), component
"[App] Capture" / release management. Suggested link: relates to DHIS2-22201.

**Title:** DHIS2 2.42.7 and 2.42.7.1 bundle Capture 107.8.1, which does not contain the DHIS2-22201 z-score fix

## Summary
The program-rule docs say that z-score results changed from "DHIS2 … 2.42.7" and "the Capture app 107.8.3". The CoP
announcement (community.dhis2.org/t/77684, 2026-10-22) says "Now available in: 42.7".

However, `dhis-2/dhis-web-server/apps-to-bundle.json` at tags **2.42.7** and **2.42.7.1** pins
`https://github.com/d2-ci/capture-app#v107.8.1`. Capture v107.8.1 locks `@dhis2/rule-engine` **3.8.2** (yarn.lock), which
still has the SD-line implementation. The fix arrived in Capture 107.8.3 (PR #4788, rule-engine 3.8.5).

The server in 2.42.7 runs rule-engine 3.8.5 (`dhis-2/pom.xml`). On a stock 2.42.7 instance where Capture was not
updated from App Hub, the bundled web Capture therefore computes the old values, and server and client disagree.
This is the mismatch the announcement warns can make the server reject events.

## Reproduction
@dhis2/rule-engine 3.8.2 vs 3.8.5 (npm), same expressions:

| Expression | 3.8.2 (in Capture 107.8.1) | 3.8.5 (2.42.7 server) | WHO |
|---|---|---|---|
| `d2:zScoreWFH(95.0, 11.6, 'F')`, the DHIS2-22201 test case | **−1.9** | −2.08 | −2.08 |
| `d2:zScoreWFH(74.3, 7.0, 'F')` | **error: "No key exist for provided parameters"** | −2.95 | −2.95 |
| `d2:zScoreWFA(9, 7.1, 'M')` | **−2** | −2.06 | −2.06 |

(growth-audit `verification/js-dhis2-capture-rules-engine/deploy_repro.sh`)

## Suggested fix
Bump the bundled Capture in the next 2.42 patch to ≥ 107.8.3. Meanwhile, add a note to the docs and the announcement:
2.42.7 users must update the Capture app from App Hub to get the corrected z-scores.
