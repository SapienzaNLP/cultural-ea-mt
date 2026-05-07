#! /usr/bin/bash

# use specific HF_CACHE
export HF_HOME="/media/ssd/moroni/cache_hf"

# python src/entity_eval.py -m sapienzanlp/Minerva-7B-instruct-v1.0 -o evaluation

# python src/entity_eval.py -m BSC-LT/salamandra-7b-instruct -o evaluation

# python src/entity_eval.py -m occiglot/occiglot-7b-de-en-instruct -o evaluation

# python src/entity_eval.py -m Qwen/Qwen2.5-7B-Instruct -o evaluation

# python src/entity_eval.py -m meta-llama/Llama-3.1-8B-Instruct -o evaluation

# python src/entity_eval.py -m occiglot/occiglot-7b-eu5-instruct -o evaluation

# python src/entity_eval.py -m utter-project/EuroLLM-9B-Instruct -o evaluation

# python src/entity_eval.py -m google/gemma-3-4b-it -o evaluation

# python src/entity_eval.py -m qwen/qwen-plus -o evaluation

# python src/entity_eval.py -m google/gemini-2.5-flash -o evaluation

python src/entity_eval.py -m openai/gpt-5-mini-2025-08-07 -o evaluation