# Sources of reference/tables/*.csv

All files are fetched by `reference/fetch_sources.sh` into `reference/sources/` (gitignored);
verify with `(cd reference/sources && sha256sum -c ../sources.sha256)`. Tables are rebuilt and
cross-checked by `reference/build_tables.py` (report: `tables/CROSSCHECK.txt`).

## Canonical source

**WHO `anthro` R package, GitHub WorldHealthOrganization/anthro, tag `v1.0.1`
(commit `0aa8151284fb6df50c9236048160b03c1715be90`), `data-raw/growthstandards/*.txt`.**
These are the WHO LMS files (`weianthro, lenanthro, bmianthro, hcanthro, acanthro, tsanthro,
ssanthro, wflanthro, wfhanthro`) as tab-separated text with the exact published decimals.
v1.0.1 is used rather than HEAD because commit `8b30b35` (2025-08-22, "Remove reference values
for age > 1826 days") truncated the age tables at 1826 days in anthro >= 1.1.0; the official WHO
tables run to 1856 days. The values for 0..1826 days are identical in both.

Also inspected: HEAD `b776d8a12b1c97369c748b561159fd2ec4f4db58` (2026-01-30, = v1.1.0
`80c8db44` + docs) and the R/sysdata.rda of both versions (exported with full 17-digit precision
in the rocker/r-ver:4.4.2 container by `sources/rda_export/export.R`).

| table file | indicator | key | rows | range |
|---|---|---|---|---|
| tables/wfa.csv | weight-for-age | sex, age (days) | 3714 | 0..1856 |
| tables/lhfa.csv | length/height-for-age (`loh` L <=730 d, H >=731 d) | sex, age | 3714 | 0..1856 |
| tables/bmi.csv | BMI-for-age (`loh` L <=730 d, H >=731 d) | sex, age | 3714 | 0..1856 |
| tables/hcfa.csv | head circumference-for-age | sex, age | 3714 | 0..1856 |
| tables/acfa.csv | arm circumference-for-age | sex, age | 3532 | 91..1856 |
| tables/tsfa.csv | triceps skinfold-for-age | sex, age | 3532 | 91..1856 |
| tables/ssfa.csv | subscapular skinfold-for-age | sex, age | 3532 | 91..1856 |
| tables/wfl.csv | weight-for-length | sex, length (cm, 0.1 step) | 1302 | 45.0..110.0 |
| tables/wfh.csv | weight-for-height | sex, height (cm, 0.1 step) | 1102 | 65.0..120.0 |

sex: 1 = boys, 2 = girls. Values are copied verbatim (decimal strings), never re-rounded.

## Independent WHO sources cross-checked (all value-by-value)

| source | URL | result |
|---|---|---|
| WHO expanded z-score tables (xlsx, L/M/S + SD4neg..SD4), 18 files | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/indicators/<indicator>/expanded-tables/<ind>-<boys/girls>-zscore-expanded-table(s).xlsx (exact URLs in fetch_sources.sh) | **identical** L, M, S for every row of every indicator (0 differences) |
| WHO igrowup SAS macro package (2007), `*.sas7bdat` | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/software/igrowup-sas.zip | **identical** (0 differences) |
| WHO igrowup SPSS package (2007), `*lms.sav` | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/software/igrowup-spss.zip | identical; aclms/hclms/sslms/tslms store L/M/S as float32, max rel. diff 5.9e-8 (float32 representation only) |
| anthro HEAD data-raw txt and sysdata.rda | github, commit b776d8a | identical for 0..1826 d; rows 1827..1856 absent (truncated, see AMBIGUITIES A1) |
| anthro v1.0.1 R/sysdata.rda | github tag v1.0.1 | identical (the binary the package actually uses) |

Conclusion: **there is a single set of WHO LMS values; all six distributions agree exactly.**
Any implementation whose LMS values differ from tables/*.csv is using modified or mis-transcribed
tables.

## Method documents (cited in RULES.md)

| doc | URL used | sha256 |
|---|---|---|
| WHO MGRS Group (2006). *WHO Child Growth Standards: Length/height-for-age, weight-for-age, weight-for-length, weight-for-height and BMI-for-age. Methods and development.* 336 pp. | https://web.archive.org/web/2019/https://www.who.int/childgrowth/standards/Technical_report.pdf (iris.who.int bitstream 10665/43413 needs JS) | see sources.sha256 (technical_report_2006.pdf) |
| WHO MGRS Group (2007). *WHO Child Growth Standards: Head circumference-for-age, arm circumference-for-age, triceps skinfold-for-age and subscapular skinfold-for-age. Methods and development.* 237 pp. | https://web.archive.org/web/2019/https://www.who.int/childgrowth/standards/second_set/technical_report_2.pdf | technical_report_2_2007.pdf |
| WHO Anthro for personal computers, version 3.2.2, 2011: Software for assessing growth and development of the world's children (manual) | https://cdn.who.int/media/docs/default-source/child-growth/child-growth-standards/software/anthro-pc-manual-v322.pdf | anthro-pc-manual-v322.pdf |
| WHO igrowup SAS macro `igrowup_standard.sas` (2007-05-22) | in igrowup-sas.zip | igrowup-sas/igrowup_standard.sas |
| anthro R package source, R/*.R | github WorldHealthOrganization/anthro @ b776d8a (= CRAN 1.1.0 code) | — |

## sha256 of every fetched file (reference/sources.sha256)

    20066947ff80fb5d7718dcae4ead71b4eb747c1d4fd871bdb3434b28dc6d303c  who/acfa-boys-zscore-expanded-tables.xlsx
    ebbfac8c73a017914c970e513bcb0534789c3ad97c5a71ab41a48c2b1b7bba5d  who/acfa-girls-zscore-expanded-tables.xlsx
    58dcb2abea0e04b1c4f8ad3511d05ec1bea03741f230ac127b93f929e4cc6fc8  who/bfa-boys-zscore-expanded-tables.xlsx
    d3817262a383cdd02553b004f1c6110527d30b729c70501d032e71caadc17529  who/bfa-girls-zscore-expanded-tables.xlsx
    89a657bc466e85f6c8f2e5e7f4635e969bdcf982bb71e519273e43896a1c3314  who/hcfa-boys-zscore-expanded-tables.xlsx
    8eec3770d1027ce1b3b96a7b89fd1e77070558a7791b17b4462cda8a813324a3  who/hcfa-girls-zscore-expanded-tables.xlsx
    c4b1c9029ab9751a5f0888e32f35c7c0287a16d361885cf911ecf23b3f7f6b4f  who/lhfa-boys-zscore-expanded-tables.xlsx
    6aa2876319449a6b1f4d825848128902114ff53c67b92b86a0c5140846013059  who/lhfa-girls-zscore-expanded-tables.xlsx
    1237308bb76040467e4003ce46681351fbfe8a20e934ba36b59b8b7d44205ae6  who/ssfa-boys-zscore-expanded-table.xlsx
    042f5e16d9839f8cf93f7cf1a307860737a1f0149d24e6cf545042c224ef380d  who/ssfa-girls-zscore-expanded-table.xlsx
    1e0a1d410516338da4fbd5e21bf8b72a5a775ed789818341159b571ce5243db6  who/tsfa-boys-zscore-expanded-tables.xlsx
    9effdedf93590d5404037cf62b4b280568592ce8502118c53d3fac8826033365  who/tsfa-girls-zscore-expanded-tables.xlsx
    b5b4748c6bfa5230e2eddafa1767629c349178b08d457f400b59422b8bfef86c  who/wfa-boys-zscore-expanded-tables.xlsx
    ee3ae12cb96c6c5541cdf43665c03ce6c984f877859a183a5f6104eb06a49a6e  who/wfa-girls-zscore-expanded-tables.xlsx
    ed3b590f9c65937a138408b13618f33684bb6406a0c56d6a2ce3fd9053a3f59f  who/wfh-boys-zscore-expanded-tables.xlsx
    fca340d5f04aa1556ac410b176b65b290e1b9ff467fc854a97f9b54ad94c9b8a  who/wfh-girls-zscore-expanded-tables.xlsx
    1a6e9a002d2692d038161bc6572a10f8b9fa0657163808141d2981a2132c59cc  who/wfl-boys-zscore-expanded-table.xlsx
    ec116b8e618ad311d34a87231346badf16c75f5c4f82222ec846e05c582bf16a  who/wfl-girls-zscore-expanded-table.xlsx
    f5f7d6cd59bc54b7e216e673f3a373153ceaca127a2230004abbf2b8beef7200  who/igrowup-sas.zip
    1143fe907b38a95b478866d2d6a8570d685176ae27950d18f20f3fd266d0443f  who/igrowup-spss.zip
    3dc2cf40b26254ff5c9ae1d23e875b7555da94abbdafd440f9e61987f50003ae  who/anthro-pc-manual-v322.pdf
    4e24f3fbbddf8365dd29ae8f512f37d3e567e1f38233236ce51efd765699220a  who/technical_report_2006.pdf
    d8a1678e07beb4d87f356ebfb1e3fc03afa429d6f5da7cb7cac08ff6db6e4b67  who/technical_report_2_2007.pdf
    7b7767d5cb380bc3dacc47ded68ea0ee6ee9703fc44e5a12b440b3abf87fcb1d  who/igrowup-sas/acanthro.sas7bdat
    900c1fa720c6934322a2ccf3e49477b0d46007c8b70cb9566c50a967b976095f  who/igrowup-sas/bmianthro.sas7bdat
    18fdff81ec26db3bf5813261ce6b978417d3b0dd3b2cf5b6aedb5e83e8ffdff7  who/igrowup-sas/hcanthro.sas7bdat
    de83b6535888941a42dd55b82dc7a07889427d775900a1a969b1d322df34874c  who/igrowup-sas/lenanthro.sas7bdat
    57fd1c839edd22eab8bf3e5afa6cc99eaa09b9e531f4809922430f477d211900  who/igrowup-sas/ssanthro.sas7bdat
    bb6ea80337464d1cfd98b3f187b524e7e86af1c429997079c1a4bad20974f0e5  who/igrowup-sas/survey.sas7bdat
    eafee86b41e9f9a95eae2909d2177b13e26f961e1d1f00b3487cfe0e53dde878  who/igrowup-sas/survey_z_rc.sas7bdat
    4fb781f4e2daf45a0fcc3a9b6d708ade58bec06e25c1b055ac2e7479f25f275e  who/igrowup-sas/survey_z_st.sas7bdat
    485e38bdefe32d842daafefdb495c1ac946836b4c1d4fd6e5c47a19b212aefb4  who/igrowup-sas/tsanthro.sas7bdat
    50edec782b648c72c3553b00c539b741ed5ab03e1904a200e9f2345afd4bf2b8  who/igrowup-sas/weianthro.sas7bdat
    84fb47aa0028abbf0c24d84ee2a4f7b9551f2a8f75bb63c178bc609d566131dc  who/igrowup-sas/wfhanthro.sas7bdat
    53070fcaed3c4383ce021ed048ea1e01c6b890c5f9044addab5133b797104862  who/igrowup-sas/wflanthro.sas7bdat
    23a86a029a05e035caeb7055df9f10dcb8e25cfc2d8f6ddbc447e5b21dff12a0  who/igrowup-sas/igrowup_standard.sas
    adf12a35f48f742e07d32ca82edbb976457abcdb572ad8000d3970ca9488b94e  who/igrowup-spss/aclms.sav
    3c5cbdf4056413d9ddcb1d26f20971e0056d85542800523f488f5b46544fa612  who/igrowup-spss/bmilms.sav
    bb7b4eec642f6a356731d9523110f7b66282212e0b0b8a30badbbd2bd4a61062  who/igrowup-spss/hazlms.sav
    7b20530f55135305f9e08bae310a35bc7be1eac59c938672b943d1f96596eb93  who/igrowup-spss/hclms.sav
    9a21eda3886c81d91e5ce89de94f6a732cb03c05a8a78ed499d388cdd14cba2f  who/igrowup-spss/Sample_igrowup.sav
    3941f492074c4aa3c94f4c872fdeb5850b8a80b42af56dd395f3cf7a687b01ca  who/igrowup-spss/Sample_igrowup_z.sav
    95ed16e407637608d7f034f1b62ae4537afee33cb18df9d82f6d00a5caf60c93  who/igrowup-spss/sslms.sav
    cd20aff0c0166e64f42524deb63fb728119a4fb213c229fc77ad7c3bf9425d44  who/igrowup-spss/tslms.sav
    4409c84c855f09d5ea9163b79ac5d237b22b0e766beb449e699d26a2f527e846  who/igrowup-spss/wazlms.sav
    8bdf5f97d473bb53db4fe7e91352e151b78c5de9f5b74626b77acf9367778c5f  who/igrowup-spss/wfhlms.sav
    20be9646f99639c5f1c36302a480a59cc52fb72432229cd687464b5b86ac7c31  who/igrowup-spss/wfllms.sav
    b85caf94cee92eaf68858d40b91927853363201f8be34cbded60cdf2028a3d73  anthro/v1.0.1/acanthro.txt
    e858a5b67d612b939b2dfee05f01554fc2a626c74a1d54170df2527e1f2a2cc1  anthro/v1.0.1/bmianthro.txt
    16ee70120c9c77de330616f7a3f61c8b672e12f89386d09818363ebf532aae8a  anthro/v1.0.1/hcanthro.txt
    7cf462b2a4f8c53946fab7ad280906a6097d6ed94ebc7a68081770d4dbcbf893  anthro/v1.0.1/lenanthro.txt
    5089fc18c895740612bf08871e9638356548b4940f256abe4249b44dcb084580  anthro/v1.0.1/ssanthro.txt
    047d3f4d149e2b16723594650731d096d78b1b3b868d0ae91d861ca70924a786  anthro/v1.0.1/sysdata.rda
    9c3a51d02c72d5389acc63c48f65ca79ba5e892304e381a4cdd81616027333b7  anthro/v1.0.1/tsanthro.txt
    2e2e5c5c1d447f50f6ef92904a581c4b429579a34f831518ae28364bc2d668c1  anthro/v1.0.1/weianthro.txt
    0050d31041c2f7d4f8a34f27e8066fd73a24806835b9e4a0de1a7ee46d54d582  anthro/v1.0.1/wfhanthro.txt
    ad470cf41b147bd2a16026e57fd17968df7bf746b9f0bf2ff85df95239643778  anthro/v1.0.1/wflanthro.txt
    1b588802bc66534abb42ead27fe6f8e8d62b26967d764eecf16d0f4a8660a7bd  anthro/head/acanthro.txt
    78a4364e99303114fb2c458d28d64c6d10ac33832a5d5b2d437bc5cea1c93a0d  anthro/head/bmianthro.txt
    e794e46f06b91223ad2c6435148dc08794a1d75b67613a652c3151201a98bf7c  anthro/head/hcanthro.txt
    709f7a11881451daf7820f022d363d5bdb93746b5361d6bd9218af6ff838e0c2  anthro/head/lenanthro.txt
    3e6e1bce0cd87998b5f061a44730860f1393cf8f6b1f5545f80b372085b40ea1  anthro/head/ssanthro.txt
    e021d51a1e95237e141d7c85382887997d62c8ccd092a791c8fad003d7a5e7c7  anthro/head/sysdata.rda
    babc2a2a6252080f4ad9ca39a27e59248142820add3151e76d959dd104146a48  anthro/head/tsanthro.txt
    bc15a6a623dd1d5beaeed1497666332aa54bc4ccd15ff9658c487d79694ab77b  anthro/head/weianthro.txt
    0050d31041c2f7d4f8a34f27e8066fd73a24806835b9e4a0de1a7ee46d54d582  anthro/head/wfhanthro.txt
    ad470cf41b147bd2a16026e57fd17968df7bf746b9f0bf2ff85df95239643778  anthro/head/wflanthro.txt

## sha256 of the built tables

    c89d6287b8886f81442fe3c208a25e428e2357aa031ce43d2c3ee1f1d0e599af  tables/acfa.csv
    99361d6ccf47828b77bd5368f9a366afe079d2cbbabacae0c9c121b234fbfcc7  tables/bmi.csv
    d02919675b29c601e68e2eb9bd6047a3866dd88e3dee1b85df08a50127f459c5  tables/hcfa.csv
    a17c1252d0293e58806b06a35c402029a5314d7603c30219a44aadd5d1f6e9c7  tables/lhfa.csv
    c41f23405e1ded3d03a60f71318353781fbc187eab983d8a58137f116245d425  tables/ssfa.csv
    fb5d0b84f632afdf60f339159ace2d136bc29ad379316cb2d6a63e9216c1b9d6  tables/tsfa.csv
    35c18444cf28af606169923ff3cb4d88cb855f437b4d0eb6fe3bbbcac6ac6077  tables/wfa.csv
    ee4f73bd7df84427abe0a9c58d5eb832d2ad9175d4b7b0aee36660f6b958d719  tables/wfh.csv
    0c4fe45c955c593ce850564ae51fe310bd0ae44a5dd9fa4041e6ca5934f9ad55  tables/wfl.csv
