#! /usr/bin/bash

# use specific HF_CACHE
export HF_HOME="/media/ssd/moroni/cache_hf"

python src/annotation_evaluation_meta.py -m sapienzanlp/Minerva-7B-instruct-v1.0 -l zh_TW

python src/annotation_evaluation_meta.py -m BSC-LT/salamandra-7b-instruct -l zh_TW

python src/annotation_evaluation_meta.py -m occiglot/occiglot-7b-de-en-instruct -l zh_TW

python src/annotation_evaluation_meta.py -m Qwen/Qwen2.5-7B-Instruct -l zh_TW

python src/annotation_evaluation_meta.py -m meta-llama/Llama-3.1-8B-Instruct -l zh_TW

python src/annotation_evaluation_meta.py -m occiglot/occiglot-7b-eu5-instruct -l zh_TW

python src/annotation_evaluation_meta.py -m utter-project/EuroLLM-9B-Instruct -l zh_TW

python src/annotation_evaluation_meta.py -m google/gemma-3-4b-it -l zh_TW

python src/annotation_evaluation_meta.py -m qwen/qwen-plus -l zh_TW