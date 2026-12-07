
## Capture web app (and Tracker Capture): which engine evaluates d2:zScore*
*(section by the js-dhis2-capture-rules-engine verifier; sources checked 2026-12-07)*

**Engine selection inside Capture.** At start-up, Capture reads the data-store key `capture/ruleEngine`
([init.ts](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/components/AppLoader/init.ts)).
The selection logic is in [rulesEngine.ts L39-L53](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core/rules/rulesEngine.ts#L39-L53):

| `capture/ruleEngine` value | Engine used |
|---|---|
| `"new"` | Kotlin engine (`@dhis2/rule-engine`) |
| `"old"` | JS engine (`@dhis2/rules-engine-javascript`, the `zScoreFunctions.ts` SD-line code) |
| absent | Kotlin only if `featureAvailable(kotlinRuleEngine)`, i.e. server minor version ≥ **42** ([support.ts L18](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core-utils/featuresSupport/support.ts#L18)); otherwise the JS engine |

This switch arrived in capture-app commit 83eb4230 (2025-03-18, DHIS2-16688), first released in v102.0.0. Before
that, Capture always used the JS engine. Capture's `minDHIS2Version` is 2.41 since commit 22fa85d2 (2026-08-11,
"stop support for 2.40").

DHIS2 confirms the split on the forum: "2.42 using a different rule engine in Capture than 2.40/2.41"
(community.dhis2.org/t/76679, 2026-09-09); DHIS2-22311 also refers to "v41 (pre-kotlin engine)".

**Kotlin rule-engine version inside Capture** (yarn.lock): v102.6.7 → 3.3.10; v106.4.0 → 3.8.1; v107.8.1 → 3.8.2;
v107.8.3 … v107.9.7 → 3.8.5 (LMS; PR #4788, DHIS2-22201); master (107.9.10) → 3.9.0.
rule-engine 3.8.2 still contains the SD-line code (`simpleFormat`, 0.5 cm exact keys); 3.8.5 and later do not.

**Bundled Capture per DHIS2 server** (`apps-to-bundle.json`; under `dhis-2/dhis-web/dhis-web-apps/` for ≤ 2.41 and
`dhis-2/dhis-web-server/` for ≥ 2.42):

| Server tag | Bundled Capture | Engine for d2:zScore* in web Capture (default config) | Server-side rule-engine (pom) | Tracker Capture bundled |
|---|---|---|---|---|
| 2.39.10.1 (EOL) | v102.6.7 | JS SD-line | – | 2.39.10 (JS SD-line copy) |
| 2.40.12 (EOL) | v106.4.0 | JS SD-line | – | 2.40.12 (JS SD-line copy) |
| 2.41.10 / 2.41.10.1 | v107.0.4 (2.41.10.1) | JS SD-line | 3.8.2 (SD-line) | 2.41.10 (JS SD-line copy) |
| **2.41.11** (2026-11-09) | **v107.9.1** | **JS SD-line** (minor 41 < 42) | **3.8.7 (LMS)** → client and server disagree | 2.41.10 |
| 2.42.7 / **2.42.7.1** | **v107.8.1** | Kotlin **3.8.2 (SD-line)** | 3.8.5 (LMS) → client and server disagree | not bundled |
| 2.43.3 (2026-12-04) | v107.9.7 | Kotlin 3.8.5 (LMS) | 3.9.0 (LMS) | not bundled |
| 2.42 / 2.43 branch heads | `#master` | Kotlin (latest) | – | – |

Notes:
* Capture is also updated from App Hub, independently of the server. The latest Capture (107.9.10) installed on a 2.41
  server **still uses the JS SD-line engine**, because the engine choice depends on the server version.
* On any server, `capture/ruleEngine = {"version":"old"}` brings back the JS SD-line engine. This override is not
  documented anywhere in the dhis2 GitHub org (code search found only capture-app source).
* The program-rule docs (dhis2-docs commit 498230eb, 2026-10-20) and the CoP announcement 77684 say the old behaviour
  applies to "DHIS2 before 2.41.11, 2.42.7, and 2.43.3, the Capture app before 107.8.3". Per the table, that is not
  true for web Capture on 2.41.11 (any Capture version), nor for the Capture bundled with 2.42.7 / 2.42.7.1.
  See js-dhis2-capture-rules-engine/ISSUE_1.md and ISSUE_2.md.
* Tracker Capture (AngularJS, `d2-tracker/dhis2.angular.services.js` L1937–L2583 at tracker-capture-app 2.41.10)
  carries the identical JS algorithm and 546 identical table rows. It is bundled through 2.41 and not in 2.42+.
# DHIS2 z-score engines: which DHIS2 component ships which engine

## Section A: Kotlin rule engine / expression-parser (server, Android, web Capture on ≥ 2.42)
*Written by the js-dhis2-expression-parser / -legacy verifier. Checked 2026-12-07.*

DHIS2 evaluates `d2:zScoreWFA/HFA/WFH` in three places. Each has its own copy of the engine:
1. **the server**: dhis2-core, which pins `dhis2-rule-engine`, which depends on `expression-parser`;
2. **Android Capture**: it pins `rule-engine-jvm` itself;
3. **web Capture**: it uses the Kotlin/JS `@dhis2/rule-engine` npm package on servers ≥ 2.42. On older servers it uses its own JavaScript engine; see Section B, owned by the js-dhis2-capture-rules-engine verifier.

The three copies can disagree. Saving an event can then fail server-side validation. DHIS2 says so itself in its announcement ([CoP 77684](https://community.dhis2.org/t/77684)).

### Engine generations
| engine | expression-parser | algorithm |
|---|---|---|
| rule-engine 2.1.8.x (Java) | 1.0.1 (Java; [Maven Central pom](https://repo1.maven.org/maven2/org/hisp/dhis/rules/rule-engine/2.1.8.3/rule-engine-2.1.8.3.pom)) | Legacy SD-line method, ±3.5 cap, WFL table up to 110 cm, 0.5 cm exact key. Same tables (girls 112 cm row corrupted, boys WFA month 28 missing), but rounds the result instead of truncating it (`DecimalFormat("##0.00")`) |
| rule-engine 3.4.0–3.8.4 | 1.3.0 – 1.4.4 (ZScore.kt/ZScoreTable.kt are byte-identical in 1.3.0, 1.4.0, 1.4.3 and 1.4.4) | Legacy SD-line method (the Kotlin port; truncates to 2 dp) |
| rule-engine **3.8.5**–3.10.0 | **1.5.0** – 1.7.0 | WHO LMS. Monthly rows by completed month; WFH picks the table by height (87 cm switch), interpolated per 0.1 cm |

Rule-engine → expression-parser pins come from `gradle/libs.versions.toml` L13 at each tag:
[v3.8.1](https://github.com/dhis2/dhis2-rule-engine/blob/2ef8d049dfdfb1778899910f18dd1c0dec91bd2e/gradle/libs.versions.toml#L13) 1.4.2 ·
[v3.8.2](https://github.com/dhis2/dhis2-rule-engine/blob/6f45208fcf967000048eb4c670d1c53e12781b31/gradle/libs.versions.toml#L13) 1.4.3 ·
[v3.8.4](https://github.com/dhis2/dhis2-rule-engine/blob/edfa5543231c3ace81041d62057d2181f1c20e7b/gradle/libs.versions.toml#L13) 1.4.4 ·
[v3.8.5](https://github.com/dhis2/dhis2-rule-engine/blob/f2bc367613ad61993e9ef77ab4fdad4a2f7274a4/gradle/libs.versions.toml#L13) **1.5.0** ·
[v3.8.7](https://github.com/dhis2/dhis2-rule-engine/blob/e10da5dfb8fadad7dcb8d8012b44e85be953b171/gradle/libs.versions.toml#L13) 1.5.2 ·
[v3.9.0](https://github.com/dhis2/dhis2-rule-engine/blob/386c10d4dc7fe01389a0f3c0ea36284815a69a62/gradle/libs.versions.toml#L13) 1.5.2 ·
[v3.9.1](https://github.com/dhis2/dhis2-rule-engine/blob/af5e8a62a9dde00caccc263c22a49a7b7e22cac3/gradle/libs.versions.toml#L13) 1.6.1 ·
[v3.10.0](https://github.com/dhis2/dhis2-rule-engine/blob/8b326f585480ee85bf459f644ad2c215eb9166ca/gradle/libs.versions.toml#L13) 1.7.0.

The LMS rewrite is expression-parser [PR #103](https://github.com/dhis2/expression-parser/pull/103). Its merge commit c8a394b is tag v1.5.0, merged 2026-10-07 (DHIS2-22201, DHIS2-21993). Between 1.5.2 and 1.7.0 only input validation changed (`ZScore.value()`); the arithmetic and tables are the same.

### DHIS2 server (dhis2-core `dhis-2/pom.xml`, property `dhis2-rule-engine.version`)
Support status is from https://releases.dhis2.org/v1/versions/stable.json (fetched 2026-12-07). Supported versions are 2.41, 2.42 and 2.43; 2.40 and older are unsupported.

| version | rule-engine | engine | source |
|---|---|---|---|
| 2.39 (branch head; last patch 2.39.10.1) | 2.1.8.3 | **legacy** (Java) | [pom L93](https://github.com/dhis2/dhis2-core/blob/967fd16fbba8cd688d50d2ccf662f4403ec5b59b/dhis-2/pom.xml#L93) |
| 2.40.12 (last patch; 2.40 unsupported) | 2.1.8.3 | **legacy** (Java). No fix released, none expected | [pom L93](https://github.com/dhis2/dhis2-core/blob/82b6022f43e051650896679afe3d7a3b43645cf8/dhis-2/pom.xml#L93) |
| 2.41.0 – 2.41.10.1 | ≤ 3.8.2 | **legacy** | [2.41.10.1 pom L81](https://github.com/dhis2/dhis2-core/blob/7fa70c5a70c6da3592407d0e71aaa970b79baae8/dhis-2/pom.xml#L81) |
| **2.41.11** (2026-11-09) | 3.8.7 | LMS | [pom L81](https://github.com/dhis2/dhis2-core/blob/3e1e99cd499fbf1b07f40277144c566bfa0639bc/dhis-2/pom.xml#L81) |
| 2.42.0 – 2.42.6 | ≤ 3.8.2 | **legacy** | [2.42.6 pom L93](https://github.com/dhis2/dhis2-core/blob/dd8bdbbab1f2d48928eb08c1c891289b5d2ed7c6/dhis-2/pom.xml#L93) |
| **2.42.7**, 2.42.7.1 | 3.8.5 | LMS | [2.42.7 pom L93](https://github.com/dhis2/dhis2-core/blob/633b694fe1091af8629de6297af32dce688feb9d/dhis-2/pom.xml#L93), [2.42.7.1 L93](https://github.com/dhis2/dhis2-core/blob/324e71c3540dee7dfb3948652d65956a07658e2d/dhis-2/pom.xml#L93) |
| 2.43.0 – 2.43.2.1 | ≤ 3.8.2 | **legacy** | [2.43.2.1 pom L94](https://github.com/dhis2/dhis2-core/blob/200318791d4037bcb0a02c305d07ec403b90a209/dhis-2/pom.xml#L94) |
| **2.43.3** (2026-12-04) | 3.9.0 | LMS | [pom L94](https://github.com/dhis2/dhis2-core/blob/541f865bdac0b4d2a7cfb78464276b885bcde834/dhis-2/pom.xml#L94) |
| branch heads 2.41 / 2.42 / 2.43 / master | 3.9.0 / 3.9.1 / 3.9.0 / 3.9.1 | LMS (expression-parser 1.5.2 / 1.6.1) | [2.41](https://github.com/dhis2/dhis2-core/blob/c042eb7c241cfb3b9f6db164c79330b42b9be126/dhis-2/pom.xml#L81), [2.42](https://github.com/dhis2/dhis2-core/blob/8972f03b96f9df0c654c12f3cc56a2bdd08ba9d7/dhis-2/pom.xml#L94), [2.43](https://github.com/dhis2/dhis2-core/blob/596aff27988b3c7e76d608595f9813ec4518d827/dhis-2/pom.xml#L95), [master](https://github.com/dhis2/dhis2-core/blob/9d27ab226921f1067c2bb43c2b2d166b726cf883/dhis-2/pom.xml#L100) |

No DHIS2 server release ships expression-parser 1.7.0 (rule-engine 3.10.0) yet. The current docs give the same version boundaries: "DHIS2 before 2.41.11, 2.42.7, and 2.43.3 … only heights in steps of 0.5 cm …" ([dhis2-docs 0c9d03a, configure-programs-in-the-maintenance-app.md L1491–1493](https://github.com/dhis2/dhis2-docs/blob/0c9d03a2edae9d8a8ac22c994bf16ed29ae07f9f/src/user/configure-programs-in-the-maintenance-app.md#L1491-L1493)).

### Android Capture (`gradle/libs.versions.toml`, `ruleEngine`)
| app | rule-engine | engine | source |
|---|---|---|---|
| ≤ 3.4.2 (3.4.2 tagged 2026-08-11) | 3.8.1 (expression-parser 1.4.2) | **legacy** | [3.4.2 L15](https://github.com/dhis2/dhis2-android-capture-app/blob/632fd65bcb2e503c340aad92e4840d74026ae8d6/gradle/libs.versions.toml#L15) |
| **3.5.0** (2026-10-16) | 3.8.5 | LMS | [3.5.0 L16](https://github.com/dhis2/dhis2-android-capture-app/blob/4eb4a5388c67c358f99e5ce27f0accb325e29624/gradle/libs.versions.toml#L16) |
| 3.5.1 (2026-11-30) | 3.9.0; SDK 1.15.1 pins expression-parser 1.6.1 | LMS | [3.5.1 L16](https://github.com/dhis2/dhis2-android-capture-app/blob/80dd55af84b8a94e406c724503b3fac18aa2203d/gradle/libs.versions.toml#L16), [SDK 1.15.1 L37](https://github.com/dhis2/dhis2-android-sdk/blob/04c85573c0f4c68f5d44a69f4e9ddafa7394ebc6/gradle/libs.versions.toml#L37) |

The engine runs on the device, so the Android version decides, not the server version. Android ≥ 3.5 connected to a legacy server (for example 2.40.12, or 2.41 before .11) computes LMS z-scores while the server computes SD-line ones.

### Web Capture app (dhis2/capture-app)
* Kotlin/JS `@dhis2/rule-engine` (package.json L17, resolved version from yarn.lock L2374–2375):
  * [v107.8.2](https://github.com/dhis2/capture-app/blob/906c94778eab822f83f39fa0c9a0cfee4632de87/package.json#L17) resolves to 3.8.4, **legacy**;
  * [v107.8.3](https://github.com/dhis2/capture-app/blob/c6f312c6f320605a657f01fc42948151d46189bc/package.json#L17) (2026-10-15) resolves to 3.8.5, LMS;
  * [master 0bfdc5d](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/package.json#L17) is on ^3.9.0.
* **Which engine Capture runs:**
  * `initRulesEngine` uses the Kotlin engine if the server has feature `kotlinRuleEngine`, which means minor version **≥ 42** ([support.ts L18](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core-utils/featuresSupport/support.ts#L18); [rulesEngine.ts L39–50](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/core_modules/capture-core/rules/rulesEngine.ts#L39-L50)).
  * Otherwise it uses its own JavaScript engine.
  * A dataStore key `capture/ruleEngine` = `{"version":"new"|"old"}` overrides this ([init.ts L184–192](https://github.com/dhis2/capture-app/blob/0bfdc5d655f2c0aea4c4fb2260a611c9bda3b68d/src/components/AppLoader/init.ts#L184-L192)).
  * Capture master supports `minDHIS2Version: '2.41'` (d2.config.js L8).
  * **Consequence:** on a 2.41 server, including 2.41.11, web Capture uses the JavaScript SD-line engine by default (Section B), even though the 2.41.11 server is on LMS. The two disagree unless an admin sets `{"version":"new"}`.

### Is the legacy engine still in supported DHIS2?
* **Server:** not in the latest patch of any supported version (2.41.11, 2.42.7.1, 2.43.3). It is in every earlier patch of those versions; those releases are not withdrawn and implementations upgrade slowly.
* It is in **all of 2.40 and older** (unsupported; 2.40.12 is the final patch and keeps rule-engine 2.1.8.3).
* **Android:** every Capture build before 3.5.0.
* **Web:** Capture < 107.8.3 on 2.42+; the JavaScript engine on 2.41 (Section B).
* The legacy SD-line code was in DHIS2 from 2019 (rule-engine [PR #15](https://github.com/dhis2/dhis2-rule-engine/pull/15) 2019-04-10, [#17](https://github.com/dhis2/dhis2-rule-engine/pull/17) 2019-08-12) until October 2026.
