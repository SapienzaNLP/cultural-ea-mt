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
from relik import Relik
from relik.inference.data.objects import RelikOutput

relik = Relik.from_pretrained("relik-ie/relik-cie-small", device="cuda")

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

def convert_to_traditional(mention):
    return convert(mention, 'zh-tw')  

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
    
    cleaned_text = convert_to_traditional(cleaned_text)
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


# Define a basic set of stop words (you can expand this list)
stop_words = {"the", "of", "and", "in", "on", "to", "a", "is", "for"}

def clean_and_tokenize(text):
    # Split the text by non-alphabetic characters (like spaces or '/')
    tokens = re.split(r'\W+', text.lower())  # Convert to lowercase and split by non-words
    # Remove stop words and return the cleaned tokens
    return [token for token in tokens if token and token not in stop_words]

def extract_entity_types(claims, property_id, entity_data, max_claims=10):
    """Extracts and tokenizes the entity types based on a given property (P31 or P279)."""
    entity_type_tokens = set()

    # Check if the property (e.g., P31 or P279) exists in the claims
    if property_id in claims:
        # Retrieve up to `max_claims` claims for this property
        claim_list = claims[property_id][:max_claims]
        
        # Loop through each claim to get the claim IDs
        for claim in claim_list:
            claim_id = claim['mainsnak']['datavalue']['value']['id']
            
            # Extract the label directly from the original response
            if claim_id in entity_data:
                # Get the label of the entity type in English
                type_label = entity_data[claim_id]['labels']['en']['value']
                
                # Tokenize the label and add each token to the set
                tokens = clean_and_tokenize(type_label)
                entity_type_tokens.update(tokens)

    return entity_type_tokens

def get_entity_types(wikidata_id, max_claims=10):
    url = f"https://www.wikidata.org/wiki/Special:EntityData/{wikidata_id}.json"
    
    # Make a single API request to get all the entity data
    response = requests.get(url)
    data = response.json()
    
    # Extract entity data
    entity_data = data['entities'].get(wikidata_id, {})
    
    # Look for the claims in the entity data
    claims = entity_data.get('claims', {})

    # Extract entity types for P31 (instance of) and P279 (subset of)
    entity_type_tokens = extract_entity_types(claims, 'P31', entity_data, max_claims)  # Instance of
    if len(entity_type_tokens) < max_claims:
        entity_type_tokens = extract_entity_types(claims, 'P279', entity_data, max_claims)  # Subset of
        print(f"subclass of: {entity_type_tokens}")

    return entity_type_tokens if entity_type_tokens else None  # Return types or None if none found

def count_matching_words(text, sentence):
    # Tokenize both strings by splitting into words
    text_words = set(text.lower().split())
    sentence_words = set(sentence.lower().split())
    
    # Return the number of common words
    return len(text_words & sentence_words)  # Intersection of both sets

def entity_process(input_file, path_to_processed, target_lang):
    # input_file = '../data/references/validation/zh_TW.jsonl'
    # path_to_processed = '../data/references/validation/zh_TW_processed.jsonl'
    show = 2
    i = 0
    with open(input_file, 'r', encoding='utf-8') as f_zh_TW, \
    open(path_to_processed, 'w') as out_f:
        validation_data = [json.loads(line) for line in f_zh_TW]

        processed = {}
        for reference in tqdm.tqdm(validation_data):
            # i += 1
            # if i > show:
            #     break
            source_titles = "Label not found"
            target_titles = "Label not found"
            wikidata_id = "Label not found"
            id = reference["id"]
            source_text = reference["source"]
            # entity_type = reference["entity_types"]
            # entity_types = set()
            # for types in entity_type:
            #     types = clean_and_tokenize(types)
            #     entity_types.update(types)
            # print(f"target type: {entity_types}")

            relik_out: RelikOutput = relik(source_text)
            span = relik_out.candidates.span[0][0]
            # print(f"candidate: {span}")

            # for item in span[:10]:
            item  = span[0]
            data = item.to_dict()
            wikidata_id = data["metadata"]["wikidata"]
            source_titles = data["text"]
            target_titles = get_wikidata_label(wikidata_id, target_lang)
                # cadidate_type = get_entity_types(wikidata_id)
                # print(f"cadidate: {source_titles}")
                # print(f"cadidate_type: {cadidate_type}")
                # if cadidate_type:
                #     print("cadidate type not none ^_^")
                #     if cadidate_type.lower() in entity_types:
                #         print("I am in ^_^")
                #         target_titles = get_wikidata_label(wikidata_id, target_lang)
                #         entity_type = cadidate_type
                #         break
            
            processed = {
                "id": reference["id"],
                "target_id": reference["wikidata_id"],
                "wikidata_id": wikidata_id,
                "entity_types": reference["entity_types"],
                # "candidate_type": entity_type,
                "source_titles": source_titles,
                "target_titles": target_titles,
                "source": reference["source"],
            }

            out_f.write(json.dumps(processed, ensure_ascii=False) + "\n")
        
        print(f"Saved {len(processed)} predictions to {path_to_processed}")

if __name__ == "__main__":
    # Translate the text to each target language
    for target_language in TARGET_LANGUAGES:
        print(f"Translating to {target_language}...")

        # The path to the references is formatted as follows:
        # data/references/{split}/{target_language}.jsonl
        path_to_references = os.path.join(
            DATA_DIR,
            "references",
            SPLIT,
            f"{LANGUAGES[target_language]}.jsonl",
        )

        path_to_processed = os.path.join(
            DATA_DIR,
            "references",
            SPLIT,
            "relik_processed",
            f"{LANGUAGES[target_language]}.jsonl",
        )

        os.makedirs(os.path.dirname(path_to_processed), exist_ok=True)

        entity_process(path_to_references, path_to_processed, LANGUAGES[target_language])
