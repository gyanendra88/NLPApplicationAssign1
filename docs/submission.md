# Final manual gate


```text
GroupName_RegisterNumber_Firstname_NLP_Assignment1_PS1.zip
```

Inside the ZIP:

```text
GroupName_RegisterNumber_Firstname_NLP_Assignment1_PS1/
│
├── GroupName_RegisterNumber_Firstname_NLP_Assignment1_PS1.ipynb
├── GroupName_RegisterNumber_Firstname_NLP_Assignment1_PS1.pdf
├── datasets/
├── supporting_files/
├── source_code/
├── evaluation_results/
├── agent_execution_traces/
├── screenshots/
├── configuration/
├── team_contributions.csv
├── requirements.txt
└── README.md
```

The final PDF must be exported from the same complete executed notebook.

Include screenshot evidence in the notebook and PDF, as required by the original assignment.

The packaging script should eventually validate:

- All eight original documents exist.
- All five tasks are completed.
- All required notebook cells have been executed.
- Required evaluation files exist.
- All benchmark counts are correct.
- Eight stress tests exist.
- Required agent traces exist.
- Required screenshot files exist.
- Required PDF exists.
- Contribution percentages total 100%.
- No secrets or credentials are packaged.

A file-presence check cannot prove screenshot authenticity or actual Remote Lab execution. Require human confirmation of these conditions.

The submission script must refuse to label an incomplete package as final.

Do not generate the final submission ZIP at the current stage because Tasks 3–5 are not yet implemented.

---


Install Pandoc and XeLaTeX for nbconvert PDF. Copy submission.example.yaml to submission.yaml privately. Validate the exported PDF visually.
