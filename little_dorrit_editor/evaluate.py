"""Evaluation logic for the Little Dorrit Editor benchmark."""

import json
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import openai
from rich.console import Console
from rich.table import Table

from little_dorrit_editor.config import get_model, ModelConfig
from little_dorrit_editor.content_cache import cached_judge, open_cache
from little_dorrit_editor.grouping import find_groups
from little_dorrit_editor.types import (
    EditAnnotation,
    EditMatch,
    EditType,
    EvaluationResult,
    ReferenceAnnotation,
)
from little_dorrit_editor.utils import extract_json_from_llm_response


def _safe_edit_type(value: Any) -> Optional[EditType]:
    """Convert raw edit type strings to the enum without raising.

    Some historical predictions contain out-of-schema values (e.g. "spelling").
    Those should not crash evaluation; returning None preserves the row while
    avoiding invalid enum construction.
    """
    if value is None:
        return None
    try:
        return EditType(str(value).lower())
    except ValueError:
        return None


def _should_retry_api_error(exc: Exception) -> bool:
    """Return True for transient API failures worth retrying."""
    if isinstance(exc, json.JSONDecodeError):
        return True

    if isinstance(exc, (openai.APIConnectionError, openai.RateLimitError, openai.InternalServerError)):
        return True

    if isinstance(exc, openai.APIStatusError):
        return exc.status_code in {408, 409, 429} or exc.status_code >= 500

    return False


def accepts_type(reference: dict[str, Any], predicted_type: str) -> bool:
    """Unannotated references retain exact type matching."""
    allowed = reference.get("acceptable_types")
    if allowed is None:
        return predicted_type == reference["type"]
    return predicted_type in allowed


class LLMJudge:
    """Judge that uses an LLM API to evaluate the correctness of predicted edits."""

    def __init__(self, model_id: str = "gpt-4o") -> None:
        """Initialize the LLM judge.

        Args:
            model_id: Model identifier from configuration
        """
        # Get model configuration
        model_config = get_model(model_id)

        # Initialize the OpenAI client with the appropriate base URL and API key
        client_params = {"api_key": model_config.api_key, "max_retries": 0}
        if model_config.endpoint:
            client_params["base_url"] = model_config.endpoint
        request_timeout_seconds = getattr(model_config, "request_timeout_seconds", None)
        if request_timeout_seconds is not None:
            client_params["timeout"] = request_timeout_seconds
        self.client = openai.Client(**client_params)
        self.model = model_config.model_name
        self.model_name = model_config.logical_name
        self.reasoning_effort = model_config.reasoning_effort
        self.openrouter_provider = (
            model_config.openrouter_provider
            if isinstance(model_config.openrouter_provider, dict)
            else None
        )
        self.openrouter_reasoning = (
            model_config.openrouter_reasoning
            if isinstance(model_config.openrouter_reasoning, dict)
            else None
        )
        self.service_tier = (
            model_config.service_tier
            if isinstance(model_config.service_tier, str)
            else None
        )
        self.max_tokens = (
            model_config.max_tokens
            if isinstance(model_config.max_tokens, int)
            else None
        )

        self.console = Console()

    def _create_prompt(
        self, ground_truth_edit: Dict[str, Any], predicted_edit: Dict[str, Any]
    ) -> str:
        """Create a prompt for the LLM to judge an edit.

        Args:
            ground_truth_edit: The ground truth edit operation
            predicted_edit: The predicted edit operation

        Returns:
            A formatted prompt string
        """
        # The category gate has already passed. Give the judge a common label
        # for context (especially for italicization), preserving the submission.
        fields = ("type", "original_text", "corrected_text")
        ground_truth_edit = {field: ground_truth_edit[field] for field in fields}
        predicted_edit = {field: predicted_edit[field] for field in fields}
        predicted_edit["type"] = ground_truth_edit["type"]
        return f"""You are a judge evaluating the accuracy of a multimodal language model in interpreting handwritten editorial corrections in printed text.

GROUND TRUTH EDIT:
```json
{json.dumps(ground_truth_edit, indent=2)}
```

PREDICTED EDIT:
```json
{json.dumps(predicted_edit, indent=2)}
```

The edit category has been verified separately. Ignore line numbers and judge only whether the prediction captures the complete intended correction.
   - Compare the actual change from original to corrected text.
   - Allow shorter or longer unchanged context around the same change.
   - For example, if ground truth shows "text" → "text," and prediction shows "some text" → "some text,", this is correct.
   - A valid category alone cannot compensate for an incorrect or incomplete correction.

Respond with a JSON object containing:
{{
  "is_correct": true/false,
  "reasoning": "Detailed explanation of your decision, addressing each criterion"
}}"""

    def evaluate_edit(
        self, ground_truth_edit: Dict[str, Any], predicted_edit: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate a single edit prediction against ground truth.

        Args:
            ground_truth_edit: The ground truth edit
            predicted_edit: The model's predicted edit

        Returns:
            A dict with evaluation results
        """
        # Direct callers also get the same category gate as score_matches.
        if not accepts_type(ground_truth_edit, predicted_edit["type"]):
            return {"is_correct": False, "reasoning": "Category not accepted for this edit"}
        prompt = self._create_prompt(ground_truth_edit, predicted_edit)

        self.console.print("[dim]Evaluating edit...[/dim]", end="")

        create_kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are an expert editor and evaluator."},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
        }

        effort = (self.reasoning_effort or "").strip().lower()
        if effort and effort != "none":
            create_kwargs["reasoning_effort"] = effort

        if self.service_tier:
            create_kwargs["service_tier"] = self.service_tier

        extra_body = {}
        if self.openrouter_provider:
            extra_body["provider"] = self.openrouter_provider

        if self.openrouter_reasoning:
            extra_body["reasoning"] = self.openrouter_reasoning

        if extra_body:
            create_kwargs["extra_body"] = extra_body

        if self.max_tokens is not None:
            create_kwargs["max_tokens"] = self.max_tokens

        response = None
        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            try:
                response = self.client.chat.completions.create(**create_kwargs)
                break
            except Exception as exc:
                if attempt == max_attempts or not _should_retry_api_error(exc):
                    raise

                backoff_seconds = 2 ** (attempt - 1)
                self.console.print(
                    " [yellow]Retrying[/yellow]"
                    f" ({type(exc).__name__}: {exc}) in {backoff_seconds}s..."
                )
                time.sleep(backoff_seconds)

        self.console.print(" [green]Done[/green]")

        result = extract_json_from_llm_response(response.choices[0].message.content)
        return result


def match_edits(
    ground_truth: EditAnnotation, prediction: EditAnnotation
) -> Tuple[List[Tuple[Dict[str, Any], Dict[str, Any]]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Match predicted edits to ground truth edits.

    Args:
        ground_truth: Ground truth annotation
        prediction: Predicted annotation

    Returns:
        Tuple of (true positives, false positives, false negatives)
    """
    # Convert to dict for easier comparison
    gt_edits = [edit.model_dump() for edit in ground_truth.edits]

    # Filter out any predicted edits without line numbers
    filtered_pred_edits = []
    skipped_count = 0
    for edit in prediction.edits:
        edit_dict = edit.model_dump()
        if edit_dict.get("line_number") is not None:
            filtered_pred_edits.append(edit_dict)
        else:
            skipped_count += 1

    # Log a warning if any edits were skipped
    if skipped_count > 0:
        console = Console()
        console.print(f"[yellow]Warning: Skipped {skipped_count} predicted edit(s) with missing line numbers[/yellow]")

    # This is a simplified matching algorithm
    true_positives = []
    false_positives = list(filtered_pred_edits)
    false_negatives = []

    for gt_edit in gt_edits:
        matched = False
        for i, pred_edit in enumerate(false_positives):
            # Match based on approximate line number (±3 lines)
            if (abs(gt_edit["line_number"] - pred_edit["line_number"]) <= 3
                # Simple text overlap check
                and (
                    gt_edit["original_text"] in pred_edit["original_text"]
                    or pred_edit["original_text"] in gt_edit["original_text"]
                    or gt_edit["corrected_text"] in pred_edit["corrected_text"]
                    or pred_edit["corrected_text"] in gt_edit["corrected_text"]
                )
            ):
                true_positives.append((gt_edit, pred_edit))
                false_positives.pop(i)
                matched = True
                break

        if not matched:
            false_negatives.append(gt_edit)

    return true_positives, false_positives, false_negatives


def calculate_metrics(
    true_positives: List[Tuple[Dict[str, Any], Dict[str, Any]]],
    false_positives: List[Dict[str, Any]],
    false_negatives: List[Dict[str, Any]],
    judgments: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Calculate evaluation metrics.

    Args:
        true_positives: List of (ground_truth, prediction) pairs
        false_positives: List of incorrect predictions
        false_negatives: List of missed ground truth edits
        judgments: LLM judgments for each true positive pair

    Returns:
        Dict of evaluation metrics
    """
    # Sum scores from judgments (using penalty-adjusted scores)
    total_score = sum(j["score"] for j in judgments)

    # Count judgments with score >= 0.5 as "correct" for binary metrics
    correct_count = sum(1 for j in judgments if j.get("is_correct_with_penalty", j["is_correct"]))

    # Calculate metrics
    if total_score == 0:
        precision = 0.0
        recall = 0.0
        f1 = 0.0
    else:
        # Using fractional scores for more nuanced evaluation
        precision = total_score / (len(judgments) + len(false_positives))
        recall = total_score / (len(judgments) + len(false_negatives))
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    # Per-edit-type metrics
    edit_types = set()
    for tp in true_positives:
        edit_types.add(tp[0]["type"].lower())
    for fp in false_positives:
        edit_types.add(fp["type"].lower())
    for fn in false_negatives:
        edit_types.add(fn["type"].lower())

    type_metrics = {}
    for edit_type in edit_types:
        # Get judgments and true positives for this type
        type_judgment_pairs = [
            (j, tp)
            for (tp, _), j in zip(true_positives, judgments)
            if tp["type"].lower() == edit_type
        ]
        type_fps = [fp for fp in false_positives if fp["type"].lower() == edit_type]
        type_fns = [fn for fn in false_negatives if fn["type"].lower() == edit_type]

        # Calculate total score for this type (using penalty-adjusted scores)
        type_total_score = sum(j["score"] for j, _ in type_judgment_pairs)

        # Count for binary metrics (judged correct after penalties)
        type_correct = sum(1 for j, _ in type_judgment_pairs if j.get("is_correct_with_penalty", j["is_correct"]))

        if type_total_score == 0:
            type_precision = 0.0
            type_recall = 0.0
            type_f1 = 0.0
        else:
            # Using fractional scores for more nuanced type-specific evaluation
            type_precision = type_total_score / (len(type_judgment_pairs) + len(type_fps))
            type_recall = type_total_score / (len(type_judgment_pairs) + len(type_fns))
            type_f1 = (
                2 * (type_precision * type_recall) / (type_precision + type_recall)
                if (type_precision + type_recall) > 0
                else 0.0
            )

        type_metrics[edit_type] = {
            "precision": type_precision,
            "recall": type_recall,
            "f1": type_f1,
            "count": len(type_judgment_pairs) + len(type_fns),
        }

    return {
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "by_type": type_metrics,
        "correct_count": correct_count,
        "total_ground_truth": len(true_positives) + len(false_negatives),
        "total_predicted": len(true_positives) + len(false_positives),
    }


def evaluate(
    ground_truth_path: Path,
    prediction_path: Path,
    model_name: str = "unnamed_model",
    llm_model: str = "gpt-4.5-preview",
) -> EvaluationResult:
    """Evaluate predictions against ground truth.

    Args:
        ground_truth_path: Path to ground truth JSON file
        prediction_path: Path to prediction JSON file
        model_name: Name of the model being evaluated
        llm_model: Model ID to use for LLM judging

    Returns:
        Evaluation results
    """
    console = Console()

    # Load annotations
    console.print(f"Loading ground truth from [bold]{ground_truth_path}[/bold]")
    with open(ground_truth_path, "r") as f:
        ground_truth_data = json.load(f)
        # Ensure consistency between "image" and "page" in edits
        if "edits" in ground_truth_data:
            for edit in ground_truth_data["edits"]:
                if "page" in edit and edit["page"] != ground_truth_data.get("image"):
                    console.print(f"[yellow]Warning: Fixing inconsistent page field in ground truth edit: {edit['page']} -> {ground_truth_data.get('image')}[/yellow]")
                    edit["page"] = ground_truth_data.get("image")
        ground_truth = ReferenceAnnotation.model_validate(ground_truth_data)

    console.print(f"Loading predictions from [bold]{prediction_path}[/bold]")
    prediction = load_prediction(prediction_path, ground_truth)
    judge = None

    def judge_content(gt, pred):
        nonlocal judge
        if judge is None:
            judge = LLMJudge(model_id=llm_model)
        return judge.evaluate_edit(gt, pred)

    # Cache only the private benchmark. Sample and standalone files stay isolated.
    directory = Path(ground_truth_path).resolve().parent
    if directory == Path("data/eval").resolve():
        with open_cache(directory / "content.sqlite3") as db:
            content = cached_judge(db, ground_truth.image, judge_content)
            details = score_matches(ground_truth, prediction, content)
    else:
        details = score_matches(ground_truth, prediction, judge_content)
    return EvaluationResult(
        model_name=model_name,
        date=datetime.now().isoformat(),
        annotator=prediction.annotator or model_name,
        annotation_date=prediction.annotation_date,
        details=details,
    )


def load_prediction(prediction_path: Path, ground_truth: EditAnnotation) -> EditAnnotation:
    """Read a prediction using the same repairs for live grading and replay."""
    console = Console()
    with open(prediction_path, "r") as f:
        prediction_data = json.load(f)
        # Ensure consistency between "image" and "page" in edits
        if "edits" in prediction_data:
            # Make a copy of edits in case we need to filter out problematic ones
            valid_edits = []

            for edit in prediction_data["edits"]:
                try:
                    # Fix inconsistent page field
                    if "page" in edit and edit["page"] != prediction_data.get("image"):
                        console.print(f"[yellow]Warning: Fixing inconsistent page field in prediction edit: {edit['page']} -> {prediction_data.get('image')}[/yellow]")
                        edit["page"] = prediction_data.get("image")

                    # Ensure all required fields exist and have valid values
                    required_fields = ["type", "original_text", "corrected_text"]
                    for field in required_fields:
                        if field not in edit or edit[field] is None:
                            if field == "type":
                                console.print(f"[yellow]Warning: Fixing missing {field} in prediction edit[/yellow]")
                                edit[field] = "unknown"
                            else:
                                console.print(f"[yellow]Warning: Fixing null {field} in prediction edit[/yellow]")
                                edit[field] = ""  # Replace null with empty string for validation

                    # Ensure line_number is an integer if present
                    if "line_number" in edit and edit["line_number"] is not None:
                        try:
                            edit["line_number"] = int(edit["line_number"])
                        except (ValueError, TypeError):
                            console.print(f"[yellow]Warning: Invalid line_number '{edit['line_number']}', setting to None[/yellow]")
                            edit["line_number"] = None

                    # Add to valid edits
                    valid_edits.append(edit)
                except Exception as e:
                    console.print(f"[red]Skipping problematic edit: {str(e)}[/red]")
                    console.print(f"[dim]{edit}[/dim]")

            # Replace edits with valid ones
            prediction_data["edits"] = valid_edits

        # Ensure top-level fields are valid
        if "image" not in prediction_data or prediction_data["image"] is None:
            prediction_data["image"] = ground_truth.image
            console.print(f"[yellow]Warning: Setting missing image field to {ground_truth.image}[/yellow]")

        if "page_number" not in prediction_data or prediction_data["page_number"] is None:
            prediction_data["page_number"] = 1
            console.print(f"[yellow]Warning: Setting missing page_number field to 1[/yellow]")

        # Try to validate with robust error handling
        try:
            prediction = EditAnnotation.model_validate(prediction_data)
        except Exception as e:
            console.print(f"[red]Error validating prediction: {str(e)}[/red]")
            console.print("[yellow]Creating empty prediction with error information[/yellow]")
            console.print(f"[dim]Problematic data: {prediction_data}[/dim]")

            # Create a minimal valid prediction
            prediction = EditAnnotation(
                image=prediction_data.get("image", ground_truth.image),
                page_number=prediction_data.get("page_number", 1),
                source="Little Dorrit",
                edits=[],
                annotator=prediction_data.get("annotator", "unknown"),
                annotation_date=prediction_data.get("annotation_date", datetime.now().isoformat()),
                verified=False,
                error=f"Validation error: {str(e)}"
            )

    return prediction


def _credited_match(gt_edit, pred_edit, reasoning, index, observed_index):
    line_diff = abs(gt_edit["line_number"] - pred_edit["line_number"])
    penalty = min(1.0, 0.1 * line_diff**2)
    score = 1.0 - penalty
    return EditMatch(
        observed_edit_num=observed_index,
        expected_edit_num=index,
        tp=score,
        fp=(1.0 - score) / 2,
        fn=(1.0 - score) / 2,
        type=_safe_edit_type(pred_edit["type"]),
        original_text=pred_edit["original_text"],
        corrected_text=pred_edit["corrected_text"],
        observed_line_number=pred_edit["line_number"],
        line_diff=line_diff,
        line_number_penalty=penalty,
        judgement=reasoning,
    )


def score_matches(
    ground_truth: EditAnnotation,
    prediction: EditAnnotation,
    judge_content: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]],
    *,
    allow_groups: bool = True,
) -> list[EditMatch]:
    """Score each reference once. Historical replays can disable grouping."""
    edit_matches: list[EditMatch] = []
    groups = find_groups(ground_truth.edits, prediction.edits) if allow_groups else []
    if groups:
        used_refs, used_preds = set(), set()
        for group in groups:
            used_refs.update(group.references)
            used_preds.update(group.predictions)
            members = [prediction.edits[i] for i in group.predictions]
            summary = " + ".join(
                f"{p.original_text!r} → {p.corrected_text!r} (line {p.line_number}, {p.type})"
                for p in members
            )
            observed_index = len(edit_matches)
            for i in group.references:
                ref = ground_truth.edits[i]
                # A split correction is one scored observation. Use its largest
                # line error so a well-located part cannot hide a bad location.
                observed = max(members, key=lambda p: abs(p.line_number - ref.line_number))
                edit = observed.model_dump()
                if len(members) > 1:
                    edit.update(type=ref.type, original_text=ref.original_text,
                                corrected_text=ref.corrected_text)
                reason = (
                    f"Exact group of {len(members)} prediction(s) and "
                    f"{len(group.references)} reference(s). "
                    f"Reference {i + 1}. Submitted edits: {summary}"
                )
                edit_matches.append(_credited_match(
                    ref.model_dump(), edit, reason, len(edit_matches), observed_index
                ))

        ground_truth = ground_truth.model_copy(update={
            "edits": [e for i, e in enumerate(ground_truth.edits) if i not in used_refs]
        })
        prediction = prediction.model_copy(update={
            "edits": [e for i, e in enumerate(prediction.edits) if i not in used_preds]
        })

    pairs, false_positives, false_negatives = match_edits(ground_truth, prediction)
    for gt_edit, pred_edit in pairs:
        judgment = {}
        if accepts_type(gt_edit, pred_edit["type"]):
            judgment = judge_content(gt_edit, pred_edit)
        if not judgment.get("is_correct") or abs(gt_edit["line_number"] - pred_edit["line_number"]) > 3:
            # match_edits pairs each reference and prediction at most once.
            false_positives.append(pred_edit)
            false_negatives.append(gt_edit)
            continue

        edit_matches.append(_credited_match(
            gt_edit, pred_edit, judgment.get("reasoning", ""), len(edit_matches), len(edit_matches)
        ))

    valid_match_index = len(edit_matches)
    # Process false positives (predicted edits that don't match any ground truth)
    for i, fp_edit in enumerate(false_positives):
        # These are pure false positives (fp=1, tp=fn=0)
        edit_match = EditMatch(
            observed_edit_num=valid_match_index + i,            # Index in predictions after valid matches
            expected_edit_num=None,                             # No matching ground truth
            tp=0.0,                                             # No true positive component
            fp=1.0,                                             # Pure false positive
            fn=0.0,                                             # No false negative component
            type=_safe_edit_type(fp_edit.get("type", "unknown")),      # Edit type from prediction
            original_text=fp_edit.get("original_text", ""),     # Text from prediction
            corrected_text=fp_edit.get("corrected_text", ""),   # Text from prediction
            observed_line_number=fp_edit.get("line_number"),    # Line number from prediction
            line_diff=None,                                     # No line difference (no match)
            line_number_penalty=0.0,                            # No penalty (no match)
            judgement="False positive: no matching ground truth edit found"
        )
        edit_matches.append(edit_match)

    # Process false negatives (ground truth edits that weren't found in the prediction)
    for i, fn_edit in enumerate(false_negatives):
        # These are pure false negatives (fn=1, tp=fp=0)
        edit_match = EditMatch(
            observed_edit_num=None,                             # No matching prediction
            expected_edit_num=valid_match_index + i,            # Index in ground truth after valid matches
            tp=0.0,                                             # No true positive component
            fp=0.0,                                             # No false positive component
            fn=1.0,                                             # Pure false negative
            type=_safe_edit_type(fn_edit.get("type", "unknown")),      # Edit type from ground truth
            original_text=fn_edit.get("original_text", ""),     # Text from ground truth
            corrected_text=fn_edit.get("corrected_text", ""),   # Text from ground truth
            observed_line_number=None,                          # No line number (no match)
            line_diff=None,                                     # No line difference (no match)
            line_number_penalty=0.0,                            # No penalty (no match)
            judgement="False negative: ground truth edit not found in prediction"
        )
        edit_matches.append(edit_match)

    return edit_matches


def display_results(result: EvaluationResult) -> None:
    """Display evaluation results in a nice table.

    Args:
        result: Evaluation results
    """
    console = Console()

    # Calculate summary metrics from detailed results
    total_tp = sum(edit.tp for edit in result.details)
    total_fp = sum(edit.fp for edit in result.details)
    total_fn = sum(edit.fn for edit in result.details)

    # Calculate precision, recall, F1
    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    recall = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    f1_score = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    # Count "correct" edits (tp >= 0.5)
    correct_count = sum(1 for edit in result.details if edit.tp >= 0.5)
    expected_count = sum(1 for edit in result.details if edit.expected_edit_num is not None)

    # Main metrics table
    table = Table(title=f"Evaluation Results for {result.model_name}")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")

    table.add_row("Precision", f"{precision:.4f}")
    table.add_row("Recall", f"{recall:.4f}")
    table.add_row("F1 Score", f"{f1_score:.4f}")
    table.add_row("Correct / Total", f"{correct_count} / {expected_count}")

    console.print(table)

    # Calculate metrics by edit type
    metrics_by_type = {}
    for edit in result.details:
        if edit.type:
            edit_type = str(edit.type)
            if edit_type not in metrics_by_type:
                metrics_by_type[edit_type] = {
                    "tp": 0.0, "fp": 0.0, "fn": 0.0, "count": 0
                }

            metrics_by_type[edit_type]["tp"] += edit.tp
            metrics_by_type[edit_type]["fp"] += edit.fp
            metrics_by_type[edit_type]["fn"] += edit.fn

            # Count as part of this type if it's a match or false negative
            if edit.expected_edit_num is not None:
                metrics_by_type[edit_type]["count"] += 1

    # Per-type metrics table
    type_table = Table(title="Results by Edit Type")
    type_table.add_column("Edit Type", style="cyan")
    type_table.add_column("Precision", style="green")
    type_table.add_column("Recall", style="green")
    type_table.add_column("F1 Score", style="green")
    type_table.add_column("Count", style="dim")

    for edit_type, metrics in metrics_by_type.items():
        type_precision = metrics["tp"] / (metrics["tp"] + metrics["fp"]) if (metrics["tp"] + metrics["fp"]) > 0 else 0.0
        type_recall = metrics["tp"] / (metrics["tp"] + metrics["fn"]) if (metrics["tp"] + metrics["fn"]) > 0 else 0.0
        type_f1 = 2 * type_precision * type_recall / (type_precision + type_recall) if (type_precision + type_recall) > 0 else 0.0

        type_table.add_row(
            edit_type,
            f"{type_precision:.4f}",
            f"{type_recall:.4f}",
            f"{type_f1:.4f}",
            str(metrics["count"]),
        )

    console.print(type_table)

    # Show details about line number penalties
    edits_with_penalties = [edit for edit in result.details if edit.line_number_penalty > 0]
    if edits_with_penalties:
        console.print("\n[bold cyan]Line Number Penalties:[/bold cyan]")
        console.print("Edits with line number differences incur penalties based on the formula: 0.1 * distance^2")
        console.print("- 1 line off: -0.1 points")
        console.print("- 2 lines off: -0.4 points")
        console.print("- 3 lines off: -0.9 points")
        console.print("- >3 lines off: -1.0 (full penalty)")

        # Get penalties and diffs
        penalties = [edit.line_number_penalty for edit in result.details if edit.line_number_penalty is not None]
        line_diffs = [edit.line_diff for edit in result.details if edit.line_diff is not None]
        non_zero_diffs = [diff for diff in line_diffs if diff > 0]

        # Calculate stats
        if penalties:
            total_penalty = sum(penalties)
            avg_penalty = total_penalty / len(penalties) if penalties else 0.0

            console.print("\n[bold cyan]Line Difference Statistics:[/bold cyan]")
            console.print(f"Total evaluated edits: {len(penalties)}")
            console.print(f"Edits with line differences: {len(non_zero_diffs)}")
            if non_zero_diffs:
                console.print(f"Average line difference: {sum(non_zero_diffs) / len(non_zero_diffs):.2f}")
            console.print(f"Total line number penalty: {total_penalty:.2f}")
            console.print(f"Average penalty per edit: {avg_penalty:.2f}")

            # Show penalties by match
            console.print("\n[bold cyan]Penalties by Match:[/bold cyan]")
            for i, edit in enumerate(edits_with_penalties):
                if edit.line_number_penalty > 0:
                    content_match = edit.tp > 0
                    final_match = edit.tp >= 0.5
                    console.print(f"{i+1}. Line diff: {edit.line_diff}, Penalty: {edit.line_number_penalty:.2f}, " +
                                  f"Content match: {'✓' if content_match else '✗'}, " +
                                  f"Final match: {'✓' if final_match else '✗'}")
