# STATS 201 progress report evidence

Reproduce the category-label count and the paired real-robot check in Figures 2 and 4. Run this command from this directory with Python 3.10 or later and an internet connection. The script uses only the standard library, checks both input hashes and writes a JSON summary to standard output.

```sh
python3 check_evidence.py
```

Local copies work with `python3 check_evidence.py --categories category_audit.csv --pairs results.jsonl`. Use the two exact release files linked in the script. The PS1 source-to-category transformation is in the repository's `senior-work-pilot/audit.py`. The [course dataset card](https://huggingface.co/datasets/DKU-STATS201-Autumn2026/yuanjun-du-robot-metrics-pilot/tree/c7d816d87accfdb4c412a35a8a45faeb00a9e51e) documents this release. [The execution dataset](https://huggingface.co/datasets/ishneet/so101-pairwise-eval/tree/e4fceebd42a9c5fc6ae78f5a79745f732acea5bb) belongs to its publisher. No raw records or media are redistributed here.

Expected output: 116 category rows, 115 with an action label, and 287 populated slots. The real-robot file contains 90 paired comparisons. Among the 37 pairs with unequal duration and score, the shorter run scores higher 13 times and lower 24 times. Of the remaining pairs, 43 tie on score only, four on duration only, and six on both. Durations use the precision in the published file. With unequal scores and an absolute time difference greater than one second, the corresponding counts are 6 and 20. The records describe three policies evaluated on one real robot by one operator. Early stops and time limits affect how long a run lasts. These checks describe task records; they do not estimate procurement returns or fit a forecasting model.

Open `research-design.drawio` with diagrams.net using **File → Open from → Device** after downloading it. The six editable boxes trace the question through measurement and evaluation to revision.

Prepared with authorized OpenAI Codex assistance on 29 November 2026. The course report describes the scope of assistance and the checks.
