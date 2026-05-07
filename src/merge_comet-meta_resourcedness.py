import os
import json
import argparse
import statistics

HIGH_RESOURCE_LANGUAGES=[
    "fr_FR",
    "de_DE",
    "it_IT",
    "ja_JP",
    "zh_TW",
    "es_ES",
    ]

LOW_RESOURCE_LANGUAGES=[
    "ko_KR",
    "th_TH",
    "tr_TR",
    "ar_AE",
]


def merge_results(input_data, metric):
    # init output structure
    output_data = {
        "baseline": {
            "high": [],
            "mid": []
        },
        "relik": {
            "high": [],
            "mid": []
        },
        "gold": {
            "high": [],
            "mid": []
        }
    }

    for prompt, langs in input_data.items():
        for lang, value in langs.items():

            if lang in HIGH_RESOURCE_LANGUAGES:
                res = "high"
            else:
                res = "mid"

            if metric == "comet":
                output_data[prompt][res].append(value)
            else:
                output_data[prompt][res].append(value["accuracy"])

    print(output_data["baseline"]["high"])

    # compute average
    output_data["baseline"]["high"] = statistics.mean(output_data["baseline"]["high"])
    output_data["baseline"]["mid"] = statistics.mean(output_data["baseline"]["mid"])
    output_data["relik"]["high"] = statistics.mean(output_data["relik"]["high"])
    output_data["relik"]["mid"] = statistics.mean(output_data["relik"]["mid"])
    output_data["gold"]["high"] = statistics.mean(output_data["gold"]["high"])
    output_data["gold"]["mid"] = statistics.mean(output_data["gold"]["mid"])

    return output_data


def main(args):
    input_folder = args.input_folder
    metric = args.metric

    if metric != "comet" and metric != "m-eta":
        raise Exception("[ERROR]: 'metric' should be 'comet' or 'm-eta'")

    load_folder = os.path.join(input_folder, metric)
    output_folder = os.path.join(input_folder, metric+"_resourcedness")

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for subdir, _, files in os.walk(load_folder):
        for file in files:
            input_filepath = os.path.join(subdir, file)


            if input_filepath.endswith(".json"):

                output_filepath = os.path.join(output_folder, file)

                with open(input_filepath, "r") as in_f, open(output_filepath, "w") as out_f:
                    input_data = json.load(in_f)

                    print(file)

                    output_data = merge_results(input_data, metric)

                    out_f.write(json.dumps(output_data, indent=4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
            prog='ProgramName',
            description='What the program does',
            epilog='Text at the bottom of help')

    parser.add_argument('-i', '--input_folder')
    parser.add_argument('-m', '--metric') # this should be comet or "m-eta"

    args = parser.parse_args()

    main(args)