import csv
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
import json
import time
import json
import os
import tqdm
import requests
from zhconv import convert
import re

SOURCE_LANGUAGE = "Italian"
TARGET_LANGUAGES = [
    "English",
    "Chinese (Traditional)",
]

# Data directory
DATA_DIR = "data"
SPLIT = "validation"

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

def clean_text(text: str) -> str:
    """
    Remove parenthetical expressions like '_(...)' and '(...)' from text.
    
    Args:
        text (str): Input text containing parenthetical expressions
        
    Returns:
        str: Cleaned text with parenthetical expressions removed
    """
    # First pattern removes expressions like '_(...)' 
    # Second pattern removes expressions like '(...)'
    patterns = [
        r'_\([^)]*\)',  # Matches _(...) pattern
        r'\s*\([^)]*\)'  # Matches (...) pattern with optional preceding whitespace
    ]
    
    cleaned_text = text
    for pattern in patterns:
        cleaned_text = re.sub(pattern, '', cleaned_text)
    
    return cleaned_text

def get_wikidata_label(entity_id, lang='en', retries=3, timeout=5):
    """Simplified version with basic timeout and retry handling"""
    if lang == 'zh_TW':
        lang = 'zh'
    fallback_map = {
        'en': [],
        'ar_AE': ['ar'],
        'de_DE': ['de'],
        'es_ES': ['es'],
        'fr_FR': ['fr'],
        'it_IT': ['it'],
        'ja_JP': ['ja'],
        'ko_KR': ['ko'],
        'th_TH': ['th'],
        'tr_TR': ['tr'],
        'zh': ['zh-hant', 'zh-tw', 'zh-hk', 'yue']
    }

    url = f"https://www.wikidata.org/wiki/Special:EntityData/{entity_id}.json"
    req = Request(url, headers={'User-Agent': 'Mozilla/5.0'})

    for attempt in range(retries):
        try:
            # Try to open URL with timeout
            with urlopen(req, timeout=timeout) as response:
                data = json.loads(response.read().decode())
                
            # Process data
            actual_entity_id = list(data['entities'].keys())[0]
            entity = data['entities'][actual_entity_id]
            # entity = data['entities'].get(entity_id, {})
            labels = entity.get('labels', {})
            
            # Check primary language
            if lang in labels:
                if lang == 'zh':
                    return clean_text(labels[lang]['value'])
                return labels[lang]['value']
            
            # Check fallbacks
            for fallback in fallback_map.get(lang, []):
                if fallback in labels:
                    return labels[fallback]['value']
            
            print(f"{entity_id},Label not found")
            return "Label not found"
            
        except (URLError, HTTPError, TimeoutError) as e:
            print(f"Attempt {attempt + 1} failed: {str(e)}")
            if attempt < retries - 1:
                time.sleep(1)  # Wait before retrying
                continue
            print(f"{entity_id},Label not found")
            return "Label not found"
        except (KeyError, json.JSONDecodeError):
            print(f"{entity_id},Label not found")
            return "Label not found"

def entity_process(input_file, path_to_processed, source_lang_code):
    """
    Process entities from the input file and save the results to the output file.
    - Load annotations from the input file.
    - For each annotation, retrieve the titles in all target languages using get_wikidata_label.
    - Save the processed results to the output file in CSV format.
      The output file contains the following fields:
        - id: unique id of the entity
        - wikidata_id: valid wikidata_id of the entity
        - entity_types: entity types of the entity (untouched from the input file)
        - source_titles: titles in the source language
        - en_titles: titles in the 1st target language
        - zh_titles: titles in the 2nd target language
    """
    # Read input CSV
    with open(input_file, "r", encoding="utf-8") as f_in, open(path_to_processed, "w", encoding="utf-8", newline='') as f_out:
        reader = csv.DictReader(f_in)
        fieldnames = [
            "id",
            "wikidata_id",
            "entity_types",
            "source_titles",
            "en_titles",
            "zh_titles"
        ]
        writer = csv.DictWriter(f_out, fieldnames=fieldnames)
        writer.writeheader()

        rows = list(reader)
        for row in tqdm.tqdm(rows):
            unique_id = row.get("wikidata_id", "")

            match = re.match(r"^(Q\d+)", unique_id)
            if match:
                valid_wikidata_id = match.group(1)
            else:
                valid_wikidata_id = unique_id  # fallback if pattern doesn't match
            wikidata_id = valid_wikidata_id
            entity_types = row.get("entity_types", "")
            # Get titles in source and target languages
            source_titles = row.get("mention", "")
            en_titles = get_wikidata_label(wikidata_id, "en")
            zh_titles = get_wikidata_label(wikidata_id, "zh_TW")

            writer.writerow({
                "id": unique_id,
                "wikidata_id": wikidata_id,
                "entity_types": entity_types,
                "source_titles": source_titles,
                "en_titles": en_titles,
                "zh_titles": zh_titles
            })

    print(f"Saved {len(rows)} predictions to {path_to_processed}")

if __name__ == "__main__":
        

    # The path to the references is formatted as follows:
    # data/references/{split}/{target_language}.jsonl
    path_to_annotations = os.path.join(
        DATA_DIR,
        "references",
        SPLIT,
        f"annotation_{LANGUAGES[SOURCE_LANGUAGE]}.csv",
    )

    path_to_processed = os.path.join(
        DATA_DIR,
        "references",
        SPLIT,
        f"annotation_{LANGUAGES[SOURCE_LANGUAGE]}_processed.csv",
    )

    os.makedirs(os.path.dirname(path_to_processed), exist_ok=True)

    entity_process(path_to_annotations, path_to_processed, LANGUAGES[SOURCE_LANGUAGE])