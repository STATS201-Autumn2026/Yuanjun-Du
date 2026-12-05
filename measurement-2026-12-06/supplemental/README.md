# Delivery, operator takeover and paid rework

Unit: one of ten attempts in recording set 1. Join the source log and the saved course judgment by recording set and zero-based episode ID. All eleven takeover intervals are episode-relative and half-open. At 30 frames per second, logged seconds equal total interval frames divided by 30. A source-labelled autonomous episode without an interval gets zero logged seconds. The frame counts retain exact precision.

Delivery judgment covers the object handover and placement. One retrospective AI reviewer assigned the project labels. A source autonomy flag of 1 means the publisher marked the episode as completed by the policy alone. These fields answer different questions.

Paid rework minutes are blank for every episode, with status Unknown. The records contain no paid-time log linked to later recovery. To populate that field, link an order, an observed repeat or recovery and paid minutes. Record zero only when coverage establishes zero paid rework.

With logged takeover, 2 of 8 episodes had a confirmed delivery, 3 a visible miss and 3 an unresolved result. Among the two episodes with zero logged takeover, 1 had a confirmed delivery and 1 was unresolved. These descriptive groups do not identify an effect of human assistance.

Episode 0 has 266 control frames (about 8.87 seconds) and a visible miss. The last takeover ends before frame 456; the roll appears falling in frame 744. Episode 5 has 265 control frames (about 8.83 seconds) and a confirmed delivery. A head-camera extract and the review rule appear in the paper.

## Rebuild from the pinned files

From the GitHub measurement release directory, run:

```sh
python supplemental/build_episode_table.py /path/to/set1/dataset project/source/data/tape_set1_labels.json /tmp/handover_episodes.csv
cmp /tmp/handover_episodes.csv supplemental/handover_episodes.csv
```

Retrieve interventions.csv, success.csv and meta/info.json from the pinned [dataset folder](https://huggingface.co/datasets/wwqcleverghost/eval-v4-react_h32_k8_s4_takeover/tree/4ce05238da5ef87903d556a2e878d6372066f5b8/set1/dataset). The script checks all three hashes and the saved annotation file. The upstream dataset lists Apache 2.0. Frame references, object-delivery labels and source notices are included in the course release.
