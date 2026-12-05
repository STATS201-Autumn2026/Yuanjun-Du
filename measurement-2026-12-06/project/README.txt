When should a firm upgrade its robots’ world model?
Yuanjun Du | English STATS 201 research paper | 5 December 2026

READ OR EDIT
The standalone PDF in the delivery folder includes the editable diagram and two
photo attribution files as attachments. For Overleaf, upload the complete ZIP
as a new project. Select main.tex as the main document and XeLaTeX as the
compiler. Figure 3 marks the tape roll during release and at the end of each clip. Figure 4 presents observed p113 counts and times beside the full cohort. The four plots and method map are included as vector PDFs. The tape
plot contains the six photographic crops. No shell escape, data download,
paid fonts, or Python setup is needed to compile the paper.

Local build: run "tectonic main.tex" from this directory. With an existing TeX
distribution, run "xelatex main.tex" twice. For the optional standalone PDF
with attachments, run:
  python3 source/attach_sources.py main.pdf paper-with-sources.pdf

FILE GUIDE
main.tex                     English paper, references and two appendices
method-map.drawio            Three editable rows linking measurement rules to observations
diagram-link.tex             Self-contained diagrams.net URL used in Appendix A
figures/                     Four figures and two views of the same map
                             method-map-body.pdf goes below the appendix heading
                             method-map.pdf includes a standalone title
source/data/                 Derived figure inputs, frozen review rule, labels
source/data/sensitivity.json Three joystick thresholds and two coverage rules
source/data/frames/          Six licensed image extracts, NOTICE and Apache 2.0
source/audit/                Raw-record checks and frame extraction
source/export_figures.py     Plot and map export to PDF
source/attach_sources.py     Embed the map and notices in a standalone PDF

REPRODUCE THE ANALYSIS
Use Python 3.11+ for the raw-record checks (standard library).
1. SO-101, original paired rows. Download results.jsonl from:
https://huggingface.co/datasets/ishneet/so101-pairwise-eval/resolve/e4fceebd42a9c5fc6ae78f5a79745f732acea5bb/results.jsonl
SHA-256: db1f5ef96f0bd52ccf5938efad6acdae1880a8ee24083bb5fd912c83db2defdf

2. HARMONIC. Obtain harmonic_1.0.0_text.tar.gz, version 1.0.0, from:
https://harplab.github.io/harmonic/
SHA-256: 6565540819ad1dd6af1ad16eae16da4622060657c9632d8f4dc20598e1c933e5

3. Tape. Set 1 at the pinned source release:
https://huggingface.co/datasets/wwqcleverghost/eval-v4-react_h32_k8_s4_takeover/tree/4ce05238da5ef87903d556a2e878d6372066f5b8/set1/dataset
The project rule and saved labels are included. Recounting labels does not
independently validate the video observations. To review those observations,
mask prior labels and apply the rule to the source clips. See frames/NOTICE.txt
under source/data for the head-camera file, checksum, crops and frame numbers.

From the project root, supply your own local paths to the original files:
  python3 source/audit/harmonic_from_archive.py /path/to/harmonic_1.0.0_text.tar.gz /tmp/harmonic.json
  python3 source/audit/derive.py /path/to/results.jsonl /tmp/harmonic.json source/data/tape_set1_labels.json /tmp/values.json
  cmp /tmp/values.json source/data/figure_values.json
  python3 source/audit/pair_detail.py /path/to/results.jsonl /tmp/pairs.json
  cmp /tmp/pairs.json source/data/pair_detail.json
  python3 source/audit/sensitivity.py /tmp/harmonic.json /tmp/checks.json
  cmp /tmp/checks.json source/data/sensitivity.json
  python3 source/audit/check_tape_labels.py source/data/tape_set1_labels.json
  python3 source/audit/build_episode_table.py /path/to/set1/dataset source/data/tape_set1_labels.json /tmp/handover_episodes.csv
  cmp /tmp/handover_episodes.csv source/data/handover_episodes.csv

The episode table links recorded takeover intervals to the saved delivery
judgments by episode in set 1. The script checks the pinned interventions.csv,
success.csv and meta/info.json and the saved labels before joining them.
Episodes 0 and 5 have 266 and 265 frames under human control at 30 frames/s.
Paid rework minutes are blank, with status Unknown, in all ten episodes.

Page 3 uses all ten attempts to calculate takeover seconds per delivery.
Sum takeover_frames for every row, including misses, and divide by 30.
The total is exactly 1,835/30 seconds. Three delivery judgments are
confirmed, three are misses and four remain unresolved. Hold the six
resolved judgments fixed. The minimum is (1,835/30)/7 = 8.74 seconds
per delivery and the maximum is (1,835/30)/3 = 20.39, rounded only at
the end. These endpoints describe this batch and the four unknown outcomes.

Expected results: 7 versus 41 distinguished controller pairs out of 90, including
34 partial-versus-zero comparisons; all ten tapes on the table at the opening frame, 3 confirmed, 3 missed and 4 unresolved
deliveries in 10 episodes; lower/lower, higher/higher and lower/higher for
17/5/2 of 24 participants, and 13/4/2 of the 19 with five attempts in both
modes. These counts hold at joystick thresholds of 0.05, 0.10 and 0.15.

Optional graphics regeneration: install reportlab. Set STATS_FONT_DIR if you
have the original Arial/Georgia fonts, or use the built-in fallback. Run
"python3 source/export_figures.py". The published PDFs in figures/ need no
regeneration for editing the manuscript. Re-extracting the original photos
requires ffmpeg and Pillow:
  python3 source/audit/extract_frames.py /path/to/head-video-file-000.mp4 source/data/frames --ffmpeg /path/to/ffmpeg

ARCHIVED DATA AND FIGURES
The local December 5 manuscript revises the December 4 opening and moves the participant example to Section 4. The following versions identify the archived project materials and data.
Course GitHub tag: https://github.com/STATS201-Autumn2026/Yuanjun-Du/tree/measurement-2026-12-04/measurement-2026-12-04
Hugging Face data: https://huggingface.co/datasets/DKU-STATS201-Autumn2026/yuanjun-du-robot-metrics-pilot/tree/4c1ef820c736ca9e9836a0458002deef1a17a46e/measurement-2026-12-04
Editable figure: https://github.com/STATS201-Autumn2026/Yuanjun-Du/blob/measurement-2026-12-04/measurement-2026-12-04/04_Method_Map.drawio
The November comparison in reference 7 still points to its original course snapshot. Independent scoring of the tape handovers is a proposed next study.

DECEMBER 6 RELEASE
The paper now follows the course template headings (Question and contribution;
Data and measurement; Method and evaluation; Initial findings and response to
feedback). Appendix A adds a numbered pipeline band. To redraw only the method
map without touching Figures 1-4, run: python3 source/map_only.py
