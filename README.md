# Ask First? Consent Requests from an AI Health Assistant

Should an AI health agent ask for permission before it acts? This project tests whether not being asked lowers people's trust in an AI assistant, their acceptance of it, and their satisfaction with it.

**Andrew K. Sanford, Colin Michael Maggard, Natalia Arroyo** · PSYCH/COMP SCI 770: Human-Computer Interaction, University of Wisconsin–Madison, Fall 2026 (instructor: Bilge Mutlu)

> **Status:** in progress. The paper is a draft and the results below are preliminary.

## Study design

In an online vignette study, 64 participants followed a patient through three stages of a clinic visit: check-in, examination and follow-up. At each stage an AI assistant, "MedHelper", either asked for consent before acting or acted and then told the participant afterwards. Every participant saw both conditions, so condition varied both within and between people.

| | |
|---|---|
| **H1** | Are trust, acceptance and satisfaction lower when participants are not asked for consent? |
| **H2** | Do trust and acceptance predict satisfaction? |
| **Exploratory** | Among participants who were asked, how do ratings relate to whether they gave or declined consent? |

## Preliminary findings

- Not being asked did not lower trust, acceptance or satisfaction. Equivalence tests ruled out within-person effects larger than 0.26 scale points.
- Most participants didn't notice MedHelper acting without asking. Only 38% of answers in the not-asked condition later reported it, and those participants rated MedHelper lower when they weren't asked. This subgroup is self-selected.
- Acceptance, and to a lesser extent trust, predicted satisfaction.
- Participants who declined consent rated MedHelper lower overall, even in stages where they weren't asked. Declines were concentrated on a request to draft a prescription.
- Participants who used AI tools in their personal lives, or had used AI for their own health, rated MedHelper more favourably. AI use for school or work was unrelated to ratings.

![Within-participant effect of not being asked for consent](figures/figure1_h1_within.png)

## Analysis

All analyses are in R:

- Linear mixed models (`lmerTest`) with person-mean centering to separate within-person from between-person effects.
- Equivalence tests (TOST) on the within-person effects.
- Cumulative link mixed models (`ordinal`) to check the single-item outcome.
- Cluster-robust standard errors (`sandwich`) and repeated-measures correlation (`rmcorr`).

## Repository structure

| Path | Contents |
|---|---|
| `scripts/clean_survey.qmd` | Cleans the raw Qualtrics export (`data/data_raw.csv` → `data/data_clean.csv`) |
| `scripts/descriptives.qmd` | Sample description and descriptive statistics |
| `scripts/inferential.qmd` | Hypothesis tests, equivalence tests, manipulation check and exploratory analyses; saves `output/inferential_results.rds` |
| `scripts/figures.qmd` | Manuscript figures, saved to `figures/` |
| `scripts/functions.R` | Shared helper functions |
| `paper/paper.qmd` | Full paper draft (renders to `paper/paper.docx`) |
| `paper/paper_acm.pdf` | The paper in ACM sigconf format (acmart), built by `paper/build_acm.R` |
| `paper/references.bib` | References |
| `figures/` | Figures in PNG and PDF |

## Reproducing the analysis

Participant data is not shared in this repository: `data/` and `output/` are git-ignored. With the raw export at `data/data_raw.csv`, render the scripts in this order from the project root (open `cs770_9a.Rproj`):

1. `scripts/clean_survey.qmd`
2. `scripts/descriptives.qmd`
3. `scripts/inferential.qmd`
4. `scripts/figures.qmd`
5. `paper/paper.qmd`
6. `Rscript paper/build_acm.R` for the ACM PDF (needs Quarto on PATH and TinyTeX)

Required packages: tidyverse, here, lmerTest, ordinal, emmeans, broom, broom.mixed, sandwich, rmcorr, performance, effectsize, gtsummary, patchwork, glue, knitr and ragg, plus tinytex for the ACM build.
