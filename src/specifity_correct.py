import argparse
import csv
import json
from collections import defaultdict
import os
# Importing the required libraries
import re
from typing import Dict, List, Set

# Data directory
DATA_DIR = "data"
SPLIT = "validation"

ENTITY_TYPES = [
    "Musical work",
    "Artwork",
    "Food",
    "Animal",
    "Plant",
    "Book",
    "Book series",
    "Fictional entity",
    "Landmark",
    "Movie",
    "Place of worship",
    "Natural place",
    "TV series",
    "Person",
]

def load_annotations(input_path: str) -> Dict[str, str]:
    annotations = {}
    with open(input_path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Remove possible whitespace
            wikidata_id = row['wikidata_id'].strip()

            # Normalize wikidata_id by removing trailing N<number> (e.g. Q677592N1 -> Q677592)
            m = re.match(r'^(Q[0-9]+)N[0-9]+$', wikidata_id)
            if m:
                wikidata_id = m.group(1)

            annotations[wikidata_id] = row['majority_vote'].strip()
        
    return annotations

def load_references(input_path: str, entity_types: List[str]) -> List[dict]:
    """
    Load data from the input file (JSONL) and return a list of dictionaries, one for each instance in the dataset.

    Args:
        input_path (str): Path to the input file.
        entity_types (List[str]): List of entity types to filter the evaluation.

    Returns:
        List[dict]: List of dictionaries, one for each instance in the dataset.
    """
    data = []

    with open(input_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            line_data = json.loads(line)

            # Skip instances with empty target list and log a warning.
            if not line_data["targets"]:
                print(f"Empty target list for instance {line_data['id']}")
                continue

            # Filter the evaluation to the specified entity types if provided.
            if entity_types and not any(
                e in line_data["entity_types"] for e in entity_types
            ):
                continue

            data.append(line_data)

    return data

def load_predictions(input_path: str) -> Dict[str, str]:
    """
    Load data from the input file (JSONL) and return a dictionary with the instance ID as key and the prediction as value.

    Args:
        input_path (str): Path to the input file.

    Returns:
        Dict[str, str]: Dictionary with the instance ID as key and the prediction as value.
    """
    data = {}

    with open(input_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            line_data = json.loads(line)
            prediction = line_data["prediction"]

            # Get the instance ID from a substring of the ID.
            pattern = re.compile(r"Q[0-9]+_[0-9]")
            match = pattern.match(line_data["id"])
            if not match:
                raise ValueError(f"Invalid instance ID: {line_data['id']}")

            instance_id = match.group(0)
            data[instance_id] = prediction

    return data

def get_mentions_from_references(data: List[dict]) -> Dict[str, Set[str]]:
    """
    Load the ground truth entity mentions from the data.

    Args:
        data (List[dict]): List of dictionaries, one for each instance in the dataset.

    Returns:
        Dict[str, Set[str]]: Dictionary with the instance ID as key and the set of entity mentions as value.
    """
    mentions = {}

    for instance in data:
        instance_id = instance["id"]
        instance_mentions = set()

        for target in instance["targets"]:
            mention = target["mention"]
            instance_mentions.add(mention)

        mentions[instance_id] = instance_mentions

    return mentions

def get_wiki_id_from_reference(data: List[dict]) -> Dict[str, Set[str]]:
    """
    Load the ground truth entity mentions from the data.

    Args:
        data (List[dict]): List of dictionaries, one for each instance in the dataset.

    Returns:
        Dict[str, Set[str]]: Dictionary with the instance ID as key and the set of entity mentions as value.
    """
    wikidata_ids = {}

    for instance in data:
        instance_id = instance["id"]
        wikidata_id = instance["wikidata_id"]

        wikidata_ids[instance_id] = wikidata_id

    return wikidata_ids


def specificity(
    annotations: Dict[str, List[dict]],
    predictions: Dict[str, str],
    mentions: Dict[str, Set[str]],
    wikidata_ids: Dict[str, str],
    result_path: str,
    verbose: bool = False,
) -> dict:
    """
    Compute the entity name translation accuracy.

    Args:
        predictions (Dict[str, str]): Predictions of the model.
        mentions (Dict[str, Set[str]]): Ground truth entity mentions.
        verbose (bool): Set to True to print every wrong match.

    Returns:
        dict: Dictionary with the following
            - correct: Number of correct matches.
            - total: Total number of instances.
            - accuracy: Accuracy of the model.
    """
    correct, total = 0, 0
    results = []
    cultural_stats = defaultdict(lambda: {'match': 0, 'total': 0})

    for instance_id, instance_mentions in mentions.items():
        # Check that there is at least one entity mention for the instance.
        assert instance_mentions, f"No mentions for instance {instance_id}"

        # Increment the total count of instances (for recall calculation).
        total += 1

        # Check that there is a prediction for the instance.
        if instance_id not in predictions:
            if verbose:
                print(
                    f"No prediction for instance {instance_id}. Check that this is expected behavior, as it may affect the evaluation."
                )
            continue

        prediction = predictions[instance_id]
        wikidata_id = wikidata_ids[instance_id]
        cultural_level = annotations[wikidata_id]
        normalized_translation = prediction.casefold()
        entity_match = False
        cultural_stats[cultural_level]['total'] += 1

        for mention in instance_mentions:
            normalized_mention = mention.casefold()

            # Check if the normalized mention is a substring of the normalized translation.
            # If it is, consider the prediction (the entity name translation) correct.
            if normalized_mention in normalized_translation:
                correct += 1
                entity_match = True
                cultural_stats[cultural_level]['match'] += 1
                break
        
        results.append({
                'id': instance_id,
                'wikidata_id': wikidata_id,
                'matched': entity_match,
                'matched_mention': mention,
                'cultural_level': cultural_level
                })

        # Log the prediction and the ground truth mentions for every wrong match if verbose is set.
        if not entity_match and verbose:
            print(f"Prediction: {prediction}")
            print(f"Ground truth mentions: {instance_mentions}")
            print("")

    summary = {
        'total': total,
        'match': correct,
        'mismatch': total - correct,
        'accuracy': correct / total if total else 0.0,
        'by_cultural_level': {
            level: {
                'match': stats['match'],
                'total': stats['total'],
                'accuracy': (stats['match'] / stats['total'] if stats['total'] else 0.0)
            } for level, stats in cultural_stats.items()
        }
    }

    print("Cultural level statistics:")
    print(f"Total: {total}, Match: {summary['match']}, Mismatch: {summary['mismatch']}, Accuracy: {summary['accuracy']:.4f}")
    print("Accuracy by cultural_level:")
    for level, stats in summary['by_cultural_level'].items():
        print(f"  Level {level}: {stats['accuracy'] :.4f} ({stats['match']}/{stats['total']})")

    with open(result_path, 'w', encoding='utf-8') as out_f:
        out_f.write(json.dumps(summary, ensure_ascii=False) + "\n")
        for rec in results:
            out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        out_f.write(json.dumps({'_summary': summary}, ensure_ascii=False) + "\n")

    return {
        "correct": correct,
        "total": total,
        "accuracy": correct / total if total > 0 else 0.0,
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                    prog='ProgramName',
                    description='What the program does',
                    epilog='Text at the bottom of help')

    parser.add_argument('-m', '--model_name')
    parser.add_argument('-i', '--inference_type')

    args = parser.parse_args()

    model_name = args.model_name
    PROMPT = args.inference_type

    if model_name == "gpt":
        SYSTEM_NAME = "gpt-5-mini-2025-08-07"

    elif model_name == "qwen":
        SYSTEM_NAME = "qwen-plus"

    elif model_name == "gemini":
        SYSTEM_NAME = "gemini-2.5-flash"

    path_to_annotations = os.path.join(
        DATA_DIR,
        "references",
        SPLIT,
        "annotation",
        'annotator_majority_vote.csv',
    )

    PATH_TO_REFERENCES = os.path.join(
        DATA_DIR,
        "references",
        SPLIT,
        "zh_TW.jsonl",
    )

    path_to_predictions = os.path.join(
        DATA_DIR,
        "predictions",
        # "submit",
        SYSTEM_NAME,
        SPLIT,
        PROMPT,
        "zh-traditional.jsonl",
    )

    path_to_results = os.path.join(
        DATA_DIR,
        "predictions",
        # "submit",
        SYSTEM_NAME,
        SPLIT,
        PROMPT,
        "annotation_results",
        "zh.jsonl",
    )

    os.makedirs(os.path.dirname(path_to_results), exist_ok=True)

    print(f"Loading data from {PATH_TO_REFERENCES}...")
    reference_data = load_references(PATH_TO_REFERENCES, ENTITY_TYPES)
    mentions = get_mentions_from_references(reference_data)
    wikidata_ids = get_wiki_id_from_reference(reference_data)
    assert len(mentions) == len(reference_data)
    print(f"Loaded {len(reference_data)} instances.")

    print(f"Loading data from {path_to_predictions}...")
    prediction_data = load_predictions(path_to_predictions)
    print(f"Loaded {len(prediction_data)} predictions.")

    annotations = load_annotations(path_to_annotations)

    entity_name_translation_accuracy = specificity(
        annotations,
        prediction_data,
        mentions,
        wikidata_ids,
        path_to_results,
    )

    print("=============================================")
    print(f"Evaluation results in ZH")
    print(f"Correct instances   = {entity_name_translation_accuracy['correct']}")
    print(f"Total instances     = {entity_name_translation_accuracy['total']}")

    accuracy = entity_name_translation_accuracy["accuracy"] * 100.0
    print("-----------------------------")
    print(f"m-ETA               = {accuracy:.2f}")
    print("=============================================")
    print("")

    # comparism(path_to_annotations, path_to_predictions, path_to_results)