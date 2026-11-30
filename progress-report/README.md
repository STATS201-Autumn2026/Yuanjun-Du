# STATS 201 progress report · November 29, 2026

The report asks whether a planning score helps a firm choose robot software. These scripts reproduce the measurement checks in the feedback draft. The dollar errors in Figure 3 come from the author's earlier simulation under assumed prices. Testing the proposed forecast on a new workcell requires linked pilot, plan-ranking and later-outcome records.

## Run the checks

Download this directory from the course repository. Use Python 3.10 or later and internet access. For the first two commands only the standard library is required.

```sh
python3 check_evidence.py
python3 check_evidence.py --check image-sample
```

- **Category and hardware audits (Figures 2 and 4).** Expect 115 of 116 category rows with a recorded action and 287 of 348 slots filled. Across 90 matched pairs on a real robot (180 attempts), the shorter run scored higher in 13 pairs and lower in 24. There were 43 score-only ties, four duration-only ties and six ties on both. At a time difference greater than one second and with unequal scores, counts were six higher and 20 lower. Seven of 180 attempts reached full task credit. The output includes stopping reasons and the pen example.
- **Blind review sample (Appendix A).** The command locates both published views for all 68 labeled records, sorts by a stable SHA-256 key and prints the ten selected file pairs without their reference actions. Identifying those records precedes the independent human review.

For the external object-level and pixel-level checks, install the three dependencies in a local Python environment.

```sh
python3 -m pip install lxml scipy Pillow
python3 check_evidence.py --check external
```

Expect 43/100 and 81/100 successful grasps for the two selected hardware pipelines in the authors' Get a Grip Table 4. Of 20 matched objects, 15 improved and five tied. In UMD frame scissors_02_00000203, mask values at (261,182) and (320,238) are 1 (grasp) and 2 (cut). Both RGB calls came from Codex before the mask lookup. These two points demonstrate the measurement procedure.

The script verifies the two pilot input hashes, the PAC Bench reference-table hash and both UMD files. For offline reruns supply the original files using `--categories` and `--pairs`, `--psv` and `--tree`, or `--paper` and `--archive-prefix` respectively. Run `python3 check_evidence.py --help` for details.

## Appendix A project method map

![Appendix A method map: question, data and unit, measurement, method, evaluation, and evidence and revision](research-design.png)

Follow one controller setup on one task from the purchase question to the evidence that sends the design back for revision. Editable source: [research-design.drawio](research-design.drawio).

## Sources and diagram

- [Fixed course dataset, data card and expected measurements](https://huggingface.co/datasets/DKU-STATS201-Autumn2026/yuanjun-du-robot-metrics-pilot/tree/7603a5b8bc6e99d2eca3438f7ed47c0eedda01c0). The repository's `senior-work-pilot/audit.py` prepares the original PS1 category table.
- [SO-101 records at source](https://huggingface.co/datasets/ishneet/so101-pairwise-eval/tree/e4fceebd42a9c5fc6ae78f5a79745f732acea5bb), [PAC Bench image references](https://huggingface.co/datasets/lens-lab/pacbench/tree/4b254a4c0e696e3c8476df0c7009f7905a43e265), [Get a Grip hardware table](https://arxiv.org/html/2410.23701v1#A5.T4), and [UMD tool-part data](https://users.umiacs.umd.edu/~fermulcm/affordance/part-affordance-dataset/index.html). Third-party data and media remain at source.
- Download [research-design.drawio](research-design.drawio) and use **File → Open from → Device** in diagrams.net. The six editable boxes trace the purchase question through measurement and evaluation to revision.

Prepared with instructor-authorized OpenAI Codex assistance. The report documents its scope.
