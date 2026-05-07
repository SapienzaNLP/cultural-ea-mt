import json
import os
import tqdm
import argparse

from vllm import LLM, SamplingParams
from transformers import AutoTokenizer

# Source language (language to translate from); default is English
SOURCE_LANGUAGE = "English"

# Target language (language to translate to); default is all languages
TARGET_LANGUAGES = [
    "Arabic",
    "Chinese (Traditional)",
    "French",
    "German",
    "Italian",
    "Japanese",
    "Korean",
    "Spanish",
    "Thai",
    "Turkish",
]

# Data directory
DATA_DIR = "data"
SPLIT = "validation"

# Mapping language to language code
LANGUAGES = {
    "Arabic": "ar_AE",
    "English": "en_US",
    "French": "fr_FR",
    "German": "de_DE",
    "Italian": "it_IT",
    "Japanese": "ja_JP",
    "Korean": "ko_KR",
    "Thai": "th_TH",
    "Turkish": "tr_TR",
    "Spanish": "es_ES",
    "Chinese (Traditional)": "zh_TW",
}

def load_references(path: str) -> dict:
    """
    Load the text to translate from the given path.

    Args:
        path (str): The path to the file containing the text to translate.

    Returns:
        references (dict): A dictionary containing the text to translate.
    """
    references = {}

    with open(path, "r") as f:

        for line in f:
            data = json.loads(line)
            references[data["id"]] = data

    print(f"Loaded {len(references)} references from {path}")
    return references


def translate_text(
    llm, # TODO: add the vllm model object type
    sampling_params, # TODO: add the vllm sampling_params object type
    tokenizer, # TODO: ...
    messages,
) -> str:
    """
    Translate the given text from the source language to the target language.

    Args:
        llm: The vllm model object.
        sampling_params: The vllm sampling_params 
        text (str): The text to translate.
        source_language (str): The source language.
        target_language (str): The target language.

    Returns:
        translation (str): The translated text.
    """

    # messages=[
    #     {
    #         "role": "system",
    #         "content": sys_content,
    #     },
    #     {"role": "user", "content": content},
    # ]

    texts = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )

    output_texts = []

    # Generate outputs
    outputs = llm.generate(texts, sampling_params, use_tqdm=True)    

    for output in outputs:
        generated_text = output.outputs[0].text
        output_texts.append(generated_text)

    return output_texts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                    prog='ProgramName',
                    description='What the program does',
                    epilog='Text at the bottom of help')

    parser.add_argument('-m', '--model_name')
    parser.add_argument('-t', '--inference_type')
    parser.add_argument('-i', '--invert_inference', action="store_true")

    args = parser.parse_args()

    model_name = args.model_name
    inference_type = args.inference_type
    invert_inference = args.invert_inference

    # Local Inference initialiazation
    sampling_params = SamplingParams(max_tokens=2048) # understand the 

    llm = LLM(model=model_name, max_model_len=3000)

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    ####

    # Translate the text to each target language
    for target_language in TARGET_LANGUAGES:
        print(f"Translating to {target_language}...")

        if inference_type == "relik":
            path_to_data = os.path.join(
                DATA_DIR,
                "references",
                SPLIT,
                "relik_processed",
                f"{LANGUAGES[target_language]}.jsonl",
            )
        elif inference_type == "gold":
            path_to_data = os.path.join(
                DATA_DIR,
                "references",
                SPLIT,
                "gold_processed",
                f"{LANGUAGES[target_language]}.jsonl",
            )
        elif inference_type == "baseline":
            path_to_data = os.path.join(
                DATA_DIR,
                "references",
                SPLIT,
                f"{LANGUAGES[target_language]}.jsonl",
            )
        else:
            raise Exception("[ERROR]: 'inference_type' must be one of the following options: ['baseline', 'relik', 'gold',]")

        path_to_predictions = os.path.join(
            DATA_DIR,
            "predictions",
            model_name.split("/")[-1],
            SPLIT,
            inference_type,
            f"{LANGUAGES[target_language]}.jsonl",
        )

        os.makedirs(os.path.dirname(path_to_predictions), exist_ok=True)

        # entity_process(path_to_references, path_to_processed)
        # Load the references
        references = load_references(path_to_data)

        with open(path_to_predictions, 'w') as out_f:
            
            messagges = []
            predictions = []

            for id, reference in tqdm.tqdm(references.items()):
                source_text = reference["source"]
                # target_text = reference["targets"][0]["translation"] # TODO: FIX THIS FOR BACKTRACK TRANSLATIONS

                source_titles = ""
                target_titles = ""

                # build prompt
                if inference_type == "relik" or inference_type == "gold":
                    source_titles = reference["source_titles"]
                    target_titles = reference["target_titles"]
                    
                    if not invert_inference:
                        sys_content = f"You are an expert translator. Translate from {SOURCE_LANGUAGE} to {target_language}. Only provide the translation without explanations. There is an entity in the sentence, the Wikipedia title of the entity in both source language and target language are given. When you translate the sentence, please use the given mention in target language. If the mention in target language is 'Label not found', then translate it word by word."
                        content = f"sentence: {source_text}, the entity in {SOURCE_LANGUAGE} is {source_titles}, in {target_language} is {target_titles}"
                    else:
                        sys_content = f"You are an expert translator. Translate from {target_language} to {SOURCE_LANGUAGE}. Only provide the translation without explanations. There is an entity in the sentence, the Wikipedia title of the entity in both source language and target language are given. When you translate the sentence, please use the given mention in target language. If the mention in target language is 'Label not found', then translate it word by word."
                        # content = f"sentence: {target_text}, the entity in {target_language} is {target_titles}, in {SOURCE_LANGUAGE} is {source_titles}"
                else:
                    if not invert_inference:
                        sys_content = f"You are an expert translator. Translate from {SOURCE_LANGUAGE} to {target_language}. Only provide the translation without explanations."
                        content = f"sentence: {source_text}"
                    else:
                        sys_content = f"You are an expert translator. Translate from {target_language} to {SOURCE_LANGUAGE}. Only provide the translation without explanations."
                        # content = f"sentence: {target_text}"
                
                if not invert_inference:
                    predictions.append({
                        "id": id,
                        "source_language": SOURCE_LANGUAGE,
                        "target_language": target_language,
                        "text": source_text,  
                        "source_titles": source_titles,
                        "target_titles": target_titles,
                    })
                else:
                    predictions.append({
                        "id": id,
                        "source_language": target_language,
                        "target_language": SOURCE_LANGUAGE,
                        # "text": target_text,  
                        "source_titles": target_titles,
                        "target_titles": source_titles,
                    })

                messagges.append([
                    {
                        "role": "system",
                        "content": sys_content,
                    },
                    {"role": "user", "content": content},
                ])
                # -------

            outputs = translate_text(
                llm, sampling_params, tokenizer, messagges
            )

            for out, pred in zip(outputs, predictions):
                out_f.write(json.dumps({**pred, **{"prediction": out}}, ensure_ascii=False) + "\n")

        print(f"Saved {len(predictions)} predictions to {path_to_predictions}")