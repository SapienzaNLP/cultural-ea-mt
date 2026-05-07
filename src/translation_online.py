import argparse
import json
import os
import tqdm
from openai import OpenAI
import requests
from zhconv import convert
import re
from google import genai
from google.genai import types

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
    SYSTEM_NAME: str,
    prompt: str,
    client: OpenAI,
    text: str,
    source_title: str,
    target_title: str,
    source_language: str,
    target_language: str,
    max_retries: int = 3,
) -> str:
    """
    Translate the given text from the source language to the target language.

    Args:
        client (OpenAI): The OpenAI client.
        text (str): The text to translate.
        source_language (str): The source language.
        target_language (str): The target language.
        max_retries (int): The maximum number of retries.

    Returns:
        translation (str): The translated text.
    """
    retries = 0
    while retries < max_retries:
        # Prompt_Original
        # sys_content = f"You are an expert translator. Translate from {source_language} to {target_language}. Only provide the translation without explanations. "
        # content = text

        # Prompt_3
        # sys_content = f"你是一個專業的翻譯者。請將一個句子從{source_language}翻譯為{target_language}。只回答翻譯不要附帶解釋。句子中有一個實體，這個實體在源語言和目標語言的mention都已經給出。翻譯時請使用目標語言的mention。如果目標語言的mention是'Label not found', 那就翻譯源語言mention并使用它。"
        # content = f"待翻譯的句子是{text}。實體在源語言的mention是{source_title}，在目標語言的mention是{target_title}。"


        if prompt == "baseline":
            # Prompt_Baseline
            sys_content = f"You are an expert translator. Translate from {source_language} to {target_language}. Only provide the translation without explanations. "
            content = f"sentence: {text}"
        else:
            sys_content = f"You are an expert translator. Translate from {source_language} to {target_language}. Only provide the translation without explanations. There is an entity in the sentence, the Wikipedia title of the entity in both source language and target language are given. When you translate the sentence, please use the given mention in target language. If the mention in target language is 'Label not found', then translate it word by word."
            content = f"sentence: {text}, the entity in {source_language} is {source_title}, in {target_language} is {target_title}"

        messages=[
                    {
                        "role": "system",
                        "content": sys_content,
                        "max_tokens": 100,
                    },
                    {"role": "user", "content": content},
                ]

        try:
            if SYSTEM_NAME == "gemini-2.5-flash":
                full_prompt = f"{sys_content}\n\n{content}"
                response = client.models.generate_content(
                model=SYSTEM_NAME,
                contents=full_prompt,
                config=GENERATION_CONFIG
                )
                if response.candidates and response.candidates[0].content.parts:
                    return response.candidates[0].content.parts[0].text
                else:
                    print(f"Warning: Empty response from Gemini")
                    return None
            else:
                response = client.chat.completions.create(
                    model=SYSTEM_NAME,
                    messages=messages,
                )
                return response.choices[0].message.content.strip()

        except Exception as e:
            retries += 1
            if retries == max_retries:
                print(f"Failed to translate text after {max_retries} attempts: {e}")
                return None
            print(f"Attempt {retries} failed: {e}. Retrying...")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                    prog='ProgramName',
                    description='What the program does',
                    epilog='Text at the bottom of help')

    parser.add_argument('-m', '--model_name')
    parser.add_argument('-i', '--inference_type')

    args = parser.parse_args()

    model_name = args.model_name
    prompt = args.inference_type

    if model_name == "gpt":
        # SYSTEM_NAME = "gpt-4o-mini-2024-07-18"
        SYSTEM_NAME = "gpt-5-mini-2025-08-07"
        API_KEY = '...'
        client = OpenAI(
            api_key=API_KEY, 
        )
    elif model_name == "qwen":
        SYSTEM_NAME = "qwen-plus"
        API_KEY = '...'
        client = OpenAI(
            api_key=API_KEY, 
            base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        )
    elif model_name == "gemini":
        SYSTEM_NAME = "gemini-2.5-flash"'
        API_KEY = '...'
        client = genai.Client(
            api_key=API_KEY, 
        )
        GENERATION_CONFIG = types.GenerateContentConfig(
            max_output_tokens=100,
            temperature=0.8,
            top_p=0.8,
            top_k=40,
            thinking_config=types.ThinkingConfig(thinking_budget=0) # Disables thinking
        )

    # Translate the text to each target language
    for target_language in TARGET_LANGUAGES:
        print(f"Translating to {target_language}...")
        if prompt == "baseline":
            path_to_inference = os.path.join(
                DATA_DIR,
                "references",
                SPLIT,
                f"{LANGUAGES[target_language]}.jsonl",
            )
        elif prompt == "relik":
            path_to_inference = os.path.join(
                DATA_DIR,
                "references",
                SPLIT,
                "relik_processed",
                f"{LANGUAGES[target_language]}.jsonl",
            )
        elif prompt == "gold":  
            path_to_inference = os.path.join(
                DATA_DIR,
                "references",
                SPLIT,
                "gold_processed",
                f"{LANGUAGES[target_language]}.jsonl",
            )

        path_to_predictions = os.path.join(
            DATA_DIR,
            "predictions",
            # "submit",
            SYSTEM_NAME,
            SPLIT,
            prompt,
            f"{LANGUAGES[target_language]}.jsonl",
        )

        os.makedirs(os.path.dirname(path_to_predictions), exist_ok=True)

        # Load the references
        references = load_references(path_to_inference)

        # If predictions file exists, load already produced ids to skip
        existing_ids = set()
        if os.path.exists(path_to_predictions):
            try:
                with open(path_to_predictions, "r") as f_exist:
                    for line in f_exist:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            obj = json.loads(line)
                            if "id" in obj:
                                existing_ids.add(obj["id"])
                        except Exception:
                            continue
                print(f"Found {len(existing_ids)} existing predictions in {path_to_predictions}, will skip them.")
            except Exception as e:
                print(f"Warning: failed to read existing predictions file {path_to_predictions}: {e}")

        # Collect new predictions, skip samples already present
        new_predictions = []
        for id, reference in tqdm.tqdm(references.items()):
            if id in existing_ids:
                continue

            source_text = reference["source"]
            wikidata_id = reference.get("wikidata_id")
            if prompt == "baseline":
                source_titles = ""
                target_titles = ""
            else:
                source_titles = reference.get("source_titles", "")
                target_titles = reference.get("target_titles", "")

            prediction = translate_text(
                SYSTEM_NAME, prompt, client, source_text, source_titles, target_titles, SOURCE_LANGUAGE, target_language
            )

            if prediction is None:
                print(f"Failed to translate text for id {id}. Skipping...")
                continue

            if prompt == "baseline":
                pred_obj = {
                    "id": id,
                    "source_language": SOURCE_LANGUAGE,
                    "target_language": target_language,
                    "text": source_text,
                    "prediction": prediction,
                }
            else:
                pred_obj = {
                    "id": id,
                    "wikidata_id": wikidata_id,
                    "source_language": SOURCE_LANGUAGE,
                    "target_language": target_language,
                    "text": source_text,
                    "source_titles": source_titles,
                    "target_titles": target_titles,
                    "prediction": prediction,
                }

            new_predictions.append(pred_obj)

        # If nothing new was produced, skip saving and go to next file
        if not new_predictions:
            print(f"No new predictions to save for {path_to_predictions}. Skipping file.")
            continue

        # Append to existing file if it exists, otherwise create and write
        mode = "a" if os.path.exists(path_to_predictions) else "w"
        try:
            with open(path_to_predictions, mode) as out_f:
                for pred in new_predictions:
                    out_f.write(json.dumps(pred, ensure_ascii=False) + "\n")
            print(f"Saved {len(new_predictions)} new predictions to {path_to_predictions}")
        except Exception as e:
            print(f"Failed to save predictions to {path_to_predictions}: {e}")

        print(f"Saved {len(new_predictions)} predictions to {path_to_predictions}")