import json
import os
import tqdm
from zhconv import convert
import argparse

def load_predictions(path: str) -> dict:
    """
    Load the text to translate from the given path.

    Args:
        path (str): The path to the file containing the text to translate.

    Returns:
        references (dict): A dictionary containing the text to translate.
    """
    predictions = {}

    with open(path, "r") as f:

        for line in f:
            data = json.loads(line)
            predictions[data["id"]] = data

    print(f"Loaded {len(predictions)} predictions from {path}")
    return predictions

def convert_to_traditional(mention):
    return convert(mention, 'zh-tw')  


def main(args):
    # Translate the text to each target language
    path_to_predictions = args.path_to_predictions
    path_to_converted = args.path_to_converted

    os.makedirs(os.path.dirname(path_to_converted), exist_ok=True)

    # Load the Predictions
    predictions = load_predictions(path_to_predictions)

    with open(path_to_converted, 'w') as out_f:
        for id, prediction in tqdm.tqdm(predictions.items()):
            predicted_text = prediction["prediction"]

            prediction_converted = convert_to_traditional(predicted_text)
            
            if prediction_converted is None:
                print(f"Failed to translate text for id {id}. Skipping...")
                continue

            prediction["prediction"] = prediction_converted

            out_f.write(json.dumps(prediction, ensure_ascii=False) + "\n")

        print(f"Saved {len(predictions)} predictions to {path_to_predictions}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                prog='ProgramName',
                description='What the program does',
                epilog='Text at the bottom of help')

    parser.add_argument('-i', '--path_to_predictions')
    parser.add_argument('-o', '--path_to_converted')

    args = parser.parse_args()

    main(args)