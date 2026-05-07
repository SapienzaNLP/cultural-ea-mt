#! /usr/bin/bash

# use specific HF_CACHE
export HF_HOME="/media/ssd/moroni/cache_hf"

# # MINERVA 7B
# python src/translate_local.py -m sapienzanlp/Minerva-7B-instruct-v1.0 -t baseline

# python src/translate_local.py -m sapienzanlp/Minerva-7B-instruct-v1.0 -t relik

# python src/translate_local.py -m sapienzanlp/Minerva-7B-instruct-v1.0 -t gold

# # SALAMANDRA 7B
# python src/translate_local.py -m BSC-LT/salamandra-7b-instruct -t baseline

# python src/translate_local.py -m BSC-LT/salamandra-7b-instruct -t relik

# python src/translate_local.py -m BSC-LT/salamandra-7b-instruct -t gold

# # OCCIGLOT-DE 7B
# python src/translate_local.py -m occiglot/occiglot-7b-de-en-instruct -t baseline

# python src/translate_local.py -m occiglot/occiglot-7b-de-en-instruct -t relik

# python src/translate_local.py -m occiglot/occiglot-7b-de-en-instruct -t gold

# # QWEN2.5 7B
# python src/translate_local.py -m Qwen/Qwen2.5-7B-Instruct -t baseline

# python src/translate_local.py -m Qwen/Qwen2.5-7B-Instruct -t relik

# python src/translate_local.py -m Qwen/Qwen2.5-7B-Instruct -t gold

# LLAMA3 8B
# python src/translate_local.py -m meta-llama/Llama-3.1-8B-Instruct -t baseline

# python src/translate_local.py -m meta-llama/Llama-3.1-8B-Instruct -t relik

# python src/translate_local.py -m meta-llama/Llama-3.1-8B-Instruct -t gold

# # OCCIGLOT-EU 7B
# python src/translate_local.py -m occiglot/occiglot-7b-eu5-instruct -t baseline

# python src/translate_local.py -m occiglot/occiglot-7b-eu5-instruct -t relik

# python src/translate_local.py -m occiglot/occiglot-7b-eu5-instruct -t gold

# # EuroLLM 9B
# python src/translate_local.py -m utter-project/EuroLLM-9B-Instruct -t baseline

# python src/translate_local.py -m utter-project/EuroLLM-9B-Instruct -t relik

# python src/translate_local.py -m utter-project/EuroLLM-9B-Instruct -t gold

# # google/gemma-3-4b-it
# python src/translate_local.py -m google/gemma-3-4b-it -t baseline

# python src/translate_local.py -m google/gemma-3-4b-it -t relik

# python src/translate_local.py -m google/gemma-3-4b-it -t gold

# TOWER+2B
# python src/translate_local.py -m Unbabel/Tower-Plus-2B -t baseline

# python src/translate_local.py -m Unbabel/Tower-Plus-2B -t relik

# python src/translate_local.py -m Unbabel/Tower-Plus-2B -t gold

# TOWER+9B
python src/translate_local.py -m Unbabel/Tower-Plus-9B -t baseline

python src/translate_local.py -m Unbabel/Tower-Plus-9B -t relik

python src/translate_local.py -m Unbabel/Tower-Plus-9B -t gold
