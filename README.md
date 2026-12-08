<p align="center">
  <img src="docs/header.png" width="100%" alt="grc-ssp-package: A System Security Plan where every control links to code and evidence, and CI fails on drift. 41 controls traced; 31 / 9 / 1 satisfied / partial / to test; 81 / 0 links checked / broken">
</p>

**A System Security Plan for a real Azure lab where every control statement links to code and evidence, the OSCAL is generated from the same data as the prose, and CI fails if they drift.** 41 NIST 800-53 Rev 5 controls (31 satisfied, 9 partial, 1 to be tested), OSCAL 1.1.2, 81 links checked and 0 broken.

[![CI](https://github.com/Saivignesh-1177/grc-ssp-package/actions/workflows/ci.yml/badge.svg)](https://github.com/Saivignesh-1177/grc-ssp-package/actions/workflows/ci.yml) [![release](https://img.shields.io/github/v/release/Saivignesh-1177/grc-ssp-package)](https://github.com/Saivignesh-1177/grc-ssp-package/releases) [![license](https://img.shields.io/github/license/Saivignesh-1177/grc-ssp-package)](LICENSE)

[![Control coverage heatmap: 41 controls by family, coloured by assessment outcome, with POA&M counts](docs/demo/coverage-heatmap.svg)](docs/demo/coverage-heatmap.svg)

The heatmap is rendered by [`tools/render_heatmap.py`](tools/render_heatmap.py) from
[`data/controls.json`](data/controls.json) and [`poam/POAM.csv`](poam/POAM.csv), and CI fails if it
no longer matches them. The system it describes is my
[Azure IAM Zero Trust Lab](https://github.com/Saivignesh-1177/azure-iam-zero-trust-lab).

## Quickstart (about a minute)

Python 3 standard library only. Nothing to install, no cloud account, no network calls after the clone.

```bash
git clone https://github.com/Saivignesh-1177/grc-ssp-package
cd grc-ssp-package
python tools/verify.py        # use python3 if that is what your system calls it
```

`verify.py` regenerates the OSCAL and the generated document sections, then runs every check CI runs.
It ends with `PASS 6 steps, generated files up to date` and exit code 0. Then open
[`ssp/SSP.md`](ssp/SSP.md) at [AC-6](ssp/SSP.md#ac-6-least-privilege) and follow the links to the
lab's code and evidence.

![Terminal recording: verify.py passes, then two deliberate breaks fail](docs/demo/demo.svg)

The recording is a real run, rendered by [`tools/render_demo.py`](tools/render_demo.py) from
[`docs/demo/demo.json`](docs/demo/demo.json). The second and third commands break the package on
purpose in a temporary copy ([`docs/demo/break_copy.py`](docs/demo/break_copy.py)): a POA&M row that
cites a control the plan does not contain, and a control outcome edited without regenerating. Both
are caught.

## Results

Measured on 2026-12-07 from a fresh clone, Windows 11, Python 3.13, `python tools/verify.py`:

| What | Result |
|---|---|
| Fresh clone plus `verify.py`, wall time | 6.7 s (verify alone: 1.8 to 7.3 s across my runs) |
| Controls in the SSP | 41: all 31 rows of the lab CSV plus 10 governance controls this package implements (AC-1, AU-1, AU-11, CA-5, CM-1, CM-3, CP-2, CP-4, IR-8, PL-2) |
| Assessment outcomes | 31 Satisfied, 9 Partially satisfied, 1 To be executed |
| Origination | 26 system-specific, 14 shared, 1 inherited |
| OSCAL output | 41 implemented-requirements, 18 components, 255 UUIDs, all internal references resolve |
| Cross-document consistency | 284 control mentions across POA&M, policies and plans, all in the catalog |
| POA&M | 15 items (3 High, 5 Moderate, 7 Low) citing 24 controls |
| Risk register | 12 risks, ratings agree with the POA&M |
| Relative links | 81 checked, 0 broken |
| FIPS 199 | Moderate (C Moderate, I Moderate, A Low) |
| Break test: POA&M cites AC-99 | 3 failures reported, exit 1 |
| Break test: CP-4 outcome edited, not regenerated | stale SAR table and stale heatmap reported, exit 1 |

The lab README says "29 controls"; its CSV has 31 rows. This package follows the CSV.

## Why this exists

Most SSPs I have read are copied from a template and edited until the control text sounds right. They
say "the organization employs least privilege" without naming a role, a scope or a test. They drift
from the system the day after they are approved, because nothing connects a sentence in the plan to
the configuration it describes. An assessor then has to rediscover the system from scratch.

I wanted the opposite: a plan where each statement can be checked against code and evidence, where
the machine-readable version (OSCAL) is generated from the same data as the prose, and where CI fails
if the two drift apart or if a POA&M item cites a control the plan does not contain.

## What's in the package

| Path | What it is |
|---|---|
| [`ssp/SSP.md`](ssp/SSP.md) | The SSP: identifier, FIPS 199 categorization, boundary diagram, data flows, ports and services, roles, inventory, inherited/shared/system-specific origination, 41 control statements |
| [`oscal/ssp.json`](oscal/ssp.json) | The same SSP as an OSCAL 1.1.2 `system-security-plan` (generated, do not edit) |
| [`data/controls.json`](data/controls.json) | Single source for the control catalog, components, roles and evidence index |
| [`data/lab-control-mapping.csv`](data/lab-control-mapping.csv) | The lab's control mapping, copied verbatim at lab commit `4228b2e` |
| [`poam/`](poam) | POA&M (CSV is authoritative, Markdown explains it): 15 items |
| [`risk/risk-register.csv`](risk/risk-register.csv) | 12 risks in cause, event, consequence form with inherent and residual scores |
| [`policies/`](policies) | Access Control, Audit and Accountability, Configuration Management |
| [`plans/incident-response-plan.md`](plans/incident-response-plan.md) | IR plan with a Key Vault secret exfiltration playbook built on the lab's KQL |
| [`plans/contingency-plan.md`](plans/contingency-plan.md) | BIA with RTO/RPO targets and a restore test procedure |
| [`assessment/SAP-and-SAR.md`](assessment/SAP-and-SAR.md) | Assessment plan and report: method per control, results from the lab's evidence run |
| [`crosswalk/hipaa-security-rule.md`](crosswalk/hipaa-security-rule.md) | Implemented controls mapped to 45 CFR 164.308/310/312, gaps included |
| [`vendor/third-party-risk-questionnaire.md`](vendor/third-party-risk-questionnaire.md) | SIG-lite style questionnaire and vendor tiering for this system |
| [`templates/`](templates) | Blank versions of every artifact above |
| [`tools/`](tools) | Generators and checks (Python 3 standard library only); [`tools/verify.py`](tools/verify.py) runs all of them |
| [`docs/demo/`](docs/demo) | The coverage heatmap and terminal demo above, both rendered from real data and real runs |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | How data, generators, checks and CI fit together |
| [`docs/WALKTHROUGH.md`](docs/WALKTHROUGH.md) | How I would walk an interviewer or auditor through this, plus exercises |

## How the documents trace to code and evidence

Each control follows the same chain: **control → implementation in the lab → validation → evidence
file**. One example, AC-6 Least Privilege:

| Step | Where |
|---|---|
| Control statement | [SSP section 13, AC-6](ssp/SSP.md#ac-6-least-privilege) |
| Implementation | Role assignment `workloadSecretReader` in lab `infra/main.bicep`, scope `.../secrets/app-db-password` |
| Validation | Lab `scripts/02-verify.sh` checks C1 and C2; test `test_workload_role_is_scoped_to_a_single_secret` |
| Evidence | Lab `evidence/2026-10-28/EVD-004-workload-role-assignments.json`, `EVD-013b-arc-server-probes.txt` |
| Assessment result | [SAR row AC-6](assessment/SAP-and-SAR.md) |
| Residual risk | None open for AC-6 on the workload; related admin-side risk in POAM-005 |

Evidence links in the SSP and OSCAL point at the lab repository pinned to commit
`4228b2e024690c520c5f317aac56666e8805a142`, so they keep pointing at the files that were assessed.

Continuous evidence for these controls is produced by a sibling project, `control-evidence-engine`.
This package is the plan; that project keeps the evidence fresh.

## How it fits together

```mermaid
%%{init: {'theme':'neutral'}}%%
flowchart LR
  csv[data/lab-control-mapping.csv<br/>copied from the lab] -->|derived, checked| data[data/controls.json<br/>single source]
  data --> bo[tools/build_oscal.py] --> oscal[oscal/ssp.json<br/>OSCAL 1.1.2 SSP]
  data --> rd[tools/render_docs.py] --> md[ssp/SSP.md sections 11 and 13<br/>SAR results table]
  data --> rh[tools/render_heatmap.py] --> svg[docs/demo/coverage-heatmap.svg]
  poam[poam/POAM.csv] --> rh
  hand[hand-written: SSP body, POA&M,<br/>risk register, policies, plans] --> cc
  oscal --> co[check_oscal.py]
  md --> cc[check_consistency.py]
  data --> cc
  poam --> cc
  md --> cl[check_links.py]
  co & cc & cl --> ci{CI: regenerate,<br/>git diff, checks}
```

More detail, including what each check does and does not cover, is in
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Regenerate and check, step by step

`tools/verify.py` runs these in order. On macOS and Linux `python3` may be the command; on Windows it is usually `python`.

```bash
python tools/build_oscal.py            # data/controls.json -> oscal/ssp.json
python tools/render_docs.py            # data/controls.json -> generated sections of SSP.md and SAR
python tools/render_heatmap.py         # data + POA&M -> docs/demo/coverage-heatmap.svg (--check to verify only)
python tools/check_oscal.py            # required OSCAL fields, references, every CSV control present
python tools/check_consistency.py      # control IDs in POA&M/policies/plans exist; CSV agreement; risk math
python tools/check_links.py            # relative Markdown links resolve
python tools/render_demo.py docs/demo/demo.json   # re-record the terminal demo (timings will differ)
```

CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs the generators and checks and fails if
regenerating changes `oscal/ssp.json`, the rendered Markdown or the heatmap, so a stale generated file
cannot be merged.

To change a control, edit `data/controls.json`, run `python tools/verify.py`, and commit the data and
the generated files together. [CONTRIBUTING.md](CONTRIBUTING.md) has the details.

## How it compares

These are differences in scope, not a ranking. Each of the projects below does something this repo does not.

| Project | What it is | How this repo differs |
|---|---|---|
| [NIST OSCAL content](https://github.com/usnistgov/oscal-content) | The official 800-53 catalogs and baseline profiles in OSCAL | This package consumes that work: `oscal/ssp.json` imports the Rev 5 Moderate profile from it. It is one system's plan, not a catalog. |
| [NIST oscal-cli](https://github.com/usnistgov/oscal-cli) | Java CLI that validates and converts OSCAL against the official schemas | My `check_oscal.py` is structural only and does not run the NIST schema. If you need schema validity, run oscal-cli on `oscal/ssp.json`. |
| [compliance-trestle](https://github.com/oscal-compass/compliance-trestle) | Python tooling for authoring and managing OSCAL documents, with Markdown round-tripping | Trestle is a general tool for many documents and teams. This repo is one worked package with about 1,200 lines of standard-library Python you can read in an evening. |
| [GSA FedRAMP automation](https://github.com/GSA/fedramp-automation) | FedRAMP's OSCAL templates, guides and validation rules | I have not applied FedRAMP's extensions or validation rules, and this is not a FedRAMP package. |
| GovReady-Q style compliance servers | A web app that builds SSPs from questionnaires and component libraries | No server and no database here: everything is files in git, reviewed in pull requests. |

## When not to use it

- **You need an authorization package.** This is a self-assessed lab with no Authorizing Official. Use it to learn the structure or as a starting point, not as something to submit.
- **You need schema-valid or FedRAMP-valid OSCAL today.** The checks here are structural. Run `oscal-cli` and FedRAMP's rules first.
- **You manage many systems or many authors.** Purpose-built tooling such as compliance-trestle scales better than a single `controls.json`.
- **Your system is not this lab.** The control text names this lab's resources. The blank [`templates/`](templates) are generic; the filled documents are not.

## Limitations

- **It is a lab, not an authorized system.** There is no Authorizing Official and no ATO. Approval
  fields say so rather than being left blank.
- **One person holds every role.** Separation of duties between identities is enforced by RBAC;
  separation between people is not possible here, and the plan says so.
- **Self-assessment.** The SAR reports results produced by the lab's own scripts on 2026-10-28. It is
  not an independent assessment. Where a test was not run, the SAR says "To be executed" or "Not
  recorded" rather than assuming a pass.
- **Tailored, not a full baseline.** The OSCAL file imports the NIST 800-53 Rev 5 Moderate profile,
  but only 41 controls are implemented. The rest of the baseline is not addressed.
- **OSCAL validation is structural.** `check_oscal.py` checks the fields the OSCAL 1.1 SSP model
  requires and internal references. I did not run the official NIST JSON schema against the file,
  because the check runs offline with the standard library only. Running it through `oscal-cli` or a
  JSON Schema validator is the next step before anyone relies on the file.
- **Inherited controls are described, not attested.** I did not review Microsoft's or GitHub's
  authorization packages or SOC reports for this lab.
- **Mappings are informational.** The HIPAA crosswalk shows what the controls would support; the lab
  holds no ePHI and no compliance claim is made.
- **SP 800-60 provisional impact values** are taken from SP 800-60 Vol. 2 Rev 1 and should be
  rechecked against the current revision before reuse.
- No personal data is included. People are referred to by role title only.

## Contributing, security, license

Bug reports, corrections to control text and new checks are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md)
and the [good first issues](https://github.com/Saivignesh-1177/grc-ssp-package/labels/good%20first%20issue).
This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). Report security problems privately as
described in [SECURITY.md](SECURITY.md). MIT licensed, see [LICENSE](LICENSE).
