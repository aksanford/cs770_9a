# Survey instrument

The Qualtrics survey used in the study ("MedHelper": ask first or act first?).

- `survey_instrument.pdf`: the full instrument, every condition and branch, with variable names. Start here.
- `content.py`: all participant-facing text (consent, vignettes, MedHelper messages, rating items, manipulation checks).
- `build_survey.py`: builds the Qualtrics survey from `content.py` through the Qualtrics API.
- `make_pdf.py`: renders the same plan to `survey_instrument.pdf`.
- `codebook.csv`: variable names, item text and value codes.

The contact email in the consent text has been removed. No participant responses are included.
