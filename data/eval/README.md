# Evaluation Data

This directory contains private evaluation data used for benchmarking models.

## Important Note

The contents of this directory are excluded from Git via the `.gitignore` file
to keep the evaluation data private. This helps maintain the integrity of the
benchmark by preventing models from being trained directly on the evaluation
data.

## Expected Structure

Place evaluation data files here using the same format as the public sample data,
with numbered pairs of image and JSON annotation files:

```
eval/
├── 101.png
├── 101.json
├── 102.png
├── 102.json
⋮
```

## Reviewing edit categories

Each reference edit retains its canonical `type`. An optional `acceptable_types`
list can contain other valid descriptions of that particular correction. Include
the canonical label once. For example, a reference that adds a comma can use
`"type": "punctuation", "acceptable_types": ["punctuation", "insertion"]`.
Omitting the list requires an exact category match. A prediction cannot grant
itself additional categories.

Review the images and references first. Pool the alternate labels by reference
edit across all scored models, hiding model identities and counts. Record the
accepted set, reasoning and uncertain readings before computing score changes.
The grader checks category eligibility before judging the text and applying
the usual line penalty. Matching still pairs at most one prediction per edit.

For an offline comparison, run `python -m scripts.replay_categories` from the
repository root with the matching private review files in
`data/eval/category_review/`. The frozen `runs.json` identifies each saved
prediction by model, page, annotation date and path. The keys in `rubric.json`
combine the page ID and one-based reference position. The blinded
`content.json` records decisions by reference ID and submitted text pair.
Save the original published `docs/results.json` as `baseline_results.json`
in the review directory before updating scores. The replay verifies every
original result against that snapshot, reuses
existing judgments for canonical matches and uses the frozen content reviews
for newly eligible ones. Outputs stay in the private review directory.

## Accessing Evaluation Data

For legitimate evaluation purposes, please contact the project maintainers to
request access to the evaluation dataset.
