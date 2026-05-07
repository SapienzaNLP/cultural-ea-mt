# Importing the required libraries
import json
import os
import re
import argparse
from collections import defaultdict
from typing import Dict, List, Set

# Whether to use the verbose mode.
VERBOSE = False

# List of entity types to be evaluated.
# Used to filter the evaluation to a specific entity type.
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

LANGUAGES=[
    "ar_AE",
    "fr_FR",
    "de_DE",
    "it_IT",
    "ja_JP",
    "ko_KR",
    "th_TH",
    "tr_TR",
    "es_ES",
    "zh_TW",
    ]

PROMPT_MODES = [
    "baseline",
    "gold",
    "relik"
]

DATA_DIR = "data"

# Change the split to "validation" or "test" to evaluate the predictions on the respective split.
SPLIT = "validation"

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


def compute_entity_name_translation_accuracy(
    predictions: Dict[str, str],
    mentions: Dict[str, Set[str]],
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
        normalized_translation = prediction.casefold()
        entity_match = False

        for mention in instance_mentions:
            normalized_mention = mention.casefold()

            # Check if the normalized mention is a substring of the normalized translation.
            # If it is, consider the prediction (the entity name translation) correct.
            if normalized_mention in normalized_translation:
                correct += 1
                entity_match = True
                break

        # Log the prediction and the ground truth mentions for every wrong match if verbose is set.
        if not entity_match and verbose:
            print(f"Prediction: {prediction}")
            print(f"Ground truth mentions: {instance_mentions}")
            print("")

    return {
        "correct": correct,
        "total": total,
        "accuracy": correct / total if total > 0 else 0.0,
    }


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


# -----

def evaluate_lang_prompt(model_name, lang, prompt, category=None):

    system_name = model_name.split("/")[-1]

    # The path to the references is formatted as follows:
    # data/references/{split}/{target_language}.jsonl
    path_to_references = os.path.join(
        DATA_DIR,
        "references",
        SPLIT,
        f"{lang}.jsonl",
    )

    # The path to the predictions is formatted as follows:
    # data/predictions/{system_name}/{split}/{target_language}.jsonl
    path_to_predictions = os.path.join(
        DATA_DIR,
        "predictions",
        system_name,
        SPLIT,
        prompt,
        f"{lang}.jsonl" if lang != "zh_TW" else f"{lang}-traditional.jsonl",
    )

    # Load the references
    print(f"Loading data from {path_to_references}...")
    reference_data = load_references(path_to_references, category if category else ENTITY_TYPES)
    mentions = get_mentions_from_references(reference_data)
    assert len(mentions) == len(reference_data)
    print(f"Loaded {len(reference_data)} instances.")
    # ---

    # Load the predictions
    print(f"Loading data from {path_to_predictions}...")
    prediction_data = load_predictions(path_to_predictions)
    print(f"Loaded {len(prediction_data)} predictions.")
    # ---


    print("Computing entity name translation accuracy...")
    entity_name_translation_accuracy = compute_entity_name_translation_accuracy(
        prediction_data,
        mentions,
        verbose=VERBOSE,
    )

    return entity_name_translation_accuracy
# ----

def main(args):

    model_name = args.model_name
    output_folder = args.output_folder
    category_splitted = args.category_splitted
    
    if category_splitted:
        evaluation_results = defaultdict(dict)

        for category in ENTITY_TYPES:
            for lang in LANGUAGES: # given a model evaluate all the languages
                for prompt in PROMPT_MODES:
                    eta_score = evaluate_lang_prompt(model_name, lang, prompt, [category])
                    
                    if not lang in evaluation_results[prompt]:
                        evaluation_results[prompt][lang] = {}

                    evaluation_results[prompt][lang][category] = eta_score

        if not os.path.exists(os.path.join(output_folder, "m-eta_category-splitted")):
            os.makedirs(os.path.join(output_folder, "m-eta_category-splitted"))

        output_path = os.path.join(output_folder, "m-eta_category-splitted", model_name.split("/")[-1]+".json")


    else:
        evaluation_results = defaultdict(dict)

        for lang in LANGUAGES: # given a model evaluate all the languages
            for prompt in PROMPT_MODES:
                eta_score = evaluate_lang_prompt(model_name, lang, prompt)
                evaluation_results[prompt][lang] = eta_score

        if not os.path.exists(os.path.join(output_folder, "m-eta")):
            os.makedirs(os.path.join(output_folder, "m-eta"))

        output_path = os.path.join(output_folder, "m-eta", model_name.split("/")[-1]+".json")

    with open(output_path, "w") as f:
        f.write(json.dumps(evaluation_results, indent=4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                prog='ProgramName',
                description='What the program does',
                epilog='Text at the bottom of help')

    parser.add_argument('-m', '--model_name')
    parser.add_argument('-o', '--output_folder')
    parser.add_argument('-c', '--category_splitted', action="store_true")

    args = parser.parse_args()

    main(args)