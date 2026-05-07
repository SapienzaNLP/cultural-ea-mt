# General imports
import json
import os
import argparse
from collections import defaultdict

# Import the comet module for the evaluation
from comet import download_model, load_from_checkpoint

COMET_MODEL_NAME = "Unbabel/wmt22-comet-da"
SYSTEM_NAME = "gpt-4o-2024-08-06"
SOURCE_LANGUAGE = "en_US"
DATA_DIR = "data"
SPLIT = "validation"
NUM_GPUS = 1
BATCH_SIZE = 32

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


def evaluate_lang_prompt(model_name, lang, prompt):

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
    references = {}

    with open(path_to_references, "r") as f:
        for line in f:
            data = json.loads(line)
            references[data["id"]] = data

    print(f"Loaded {len(references)} references from {path_to_references}")
    # ---

    # Load the predictions
    predictions = {}

    with open(path_to_predictions, "r") as f:
        for line in f:
            data = json.loads(line)
            predictions[data["id"]] = data

    print(f"Loaded {len(predictions)} predictions from {path_to_references}")
    # ---

    # Get all those references that have a corresponding prediction
    ids = set(references.keys()) & set(predictions.keys())
    num_missing_predictions = len(references) - len(ids)

    if num_missing_predictions > 0:
        print(f"Missing predictions for {num_missing_predictions} references")
    else:
        print("All references have a corresponding prediction")
    # ---

    instance_ids = {}
    instances = []
    current_index = 0

    for id in sorted(list(ids)):
        reference = references[id]
        prediction = predictions[id]

        for target in reference["targets"]:
            instances.append(
                {
                    "src": reference["source"],
                    "ref": target["translation"],
                    "mt": prediction["prediction"],
                }
            )

        instance_ids[id] = [current_index, current_index + len(reference["targets"])]
        current_index += len(reference["targets"])

    print(f"Created {len(instances)} instances")

    # Download the model
    model_path = download_model(COMET_MODEL_NAME)

    # Load the model
    model = load_from_checkpoint(model_path)

    # Compute the scores
    outputs = model.predict(instances, batch_size=BATCH_SIZE, gpus=NUM_GPUS)

    # Extract the scores
    scores = outputs.scores
    max_scores = []

    for id, indices in instance_ids.items():
        # Get the max score for each reference
        max_score = max(scores[indices[0] : indices[1]])
        max_scores.append(max_score)

    # Compute the average score while taking into account the missing predictions (which are considered as 0)
    system_score = sum(max_scores) / (len(max_scores) + num_missing_predictions)

    print(f"Model name: {model_name} | Lang {lang} | Prompt | COMET: {100.*system_score:.2f}")

    return system_score



def main(args):

    model_name = args.model_name
    output_folder = args.output_folder

    evaluation_results = defaultdict(dict)

    for lang in LANGUAGES: # given a model evaluate all the languages
        for prompt in PROMPT_MODES:
            comet_score = evaluate_lang_prompt(model_name, lang, prompt)
            evaluation_results[prompt][lang] = comet_score


    if not os.path.exists(os.path.join(output_folder, "comet")):
        os.makedirs(os.path.join(output_folder, "comet"))

    
    output_path = os.path.join(output_folder, "comet", model_name.split("/")[-1]+".json")

    with open(output_path, "w") as f:
        f.write(json.dumps(evaluation_results, indent=4))
        

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                prog='ProgramName',
                description='What the program does',
                epilog='Text at the bottom of help')

    parser.add_argument('-m', '--model_name')
    parser.add_argument('-o', '--output_folder')

    args = parser.parse_args()

    main(args)