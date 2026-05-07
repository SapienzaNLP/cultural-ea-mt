#! /usr/bin/bash

# use specific HF_CACHE
export HF_HOME="/media/ssd/moroni/cache_hf"

# # EUROLLM
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/EuroLLM-9B-Instruct/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/EuroLLM-9B-Instruct/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/EuroLLM-9B-Instruct/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/EuroLLM-9B-Instruct/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/EuroLLM-9B-Instruct/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/EuroLLM-9B-Instruct/validation/relik/zh_TW-traditional.jsonl

# # GEMMA
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gemma-3-4b-it/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gemma-3-4b-it/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gemma-3-4b-it/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gemma-3-4b-it/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gemma-3-4b-it/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gemma-3-4b-it/validation/relik/zh_TW-traditional.jsonl

# # Llama
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Llama-3.1-8B-Instruct/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Llama-3.1-8B-Instruct/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Llama-3.1-8B-Instruct/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Llama-3.1-8B-Instruct/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Llama-3.1-8B-Instruct/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Llama-3.1-8B-Instruct/validation/relik/zh_TW-traditional.jsonl

# # Minerva
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Minerva-7B-instruct-v1.0/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Minerva-7B-instruct-v1.0/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Minerva-7B-instruct-v1.0/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Minerva-7B-instruct-v1.0/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Minerva-7B-instruct-v1.0/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Minerva-7B-instruct-v1.0/validation/relik/zh_TW-traditional.jsonl

# # occiglot eu
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-eu5-instruct/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-eu5-instruct/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-eu5-instruct/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-eu5-instruct/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-eu5-instruct/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-eu5-instruct/validation/relik/zh_TW-traditional.jsonl

# # occiglot de-en
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-de-en-instruct/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-de-en-instruct/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-de-en-instruct/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-de-en-instruct/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-de-en-instruct/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/occiglot-7b-de-en-instruct/validation/relik/zh_TW-traditional.jsonl

# # QWEN
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Qwen2.5-7B-Instruct/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Qwen2.5-7B-Instruct/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Qwen2.5-7B-Instruct/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Qwen2.5-7B-Instruct/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Qwen2.5-7B-Instruct/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/Qwen2.5-7B-Instruct/validation/relik/zh_TW-traditional.jsonl

# # Salamandra
# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/salamandra-7b-instruct/validation/baseline/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/salamandra-7b-instruct/validation/baseline/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/salamandra-7b-instruct/validation/gold/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/salamandra-7b-instruct/validation/gold/zh_TW-traditional.jsonl

# python src/convert2traditional.py \
#     -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/salamandra-7b-instruct/validation/relik/zh_TW.jsonl \
#     -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/salamandra-7b-instruct/validation/relik/zh_TW-traditional.jsonl

# GPT
python src/convert2traditional.py \
    -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gpt-5-mini-2025-08-07/validation/baseline/zh_TW.jsonl \
    -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gpt-5-mini-2025-08-07/validation/baseline/zh_TW-traditional.jsonl

python src/convert2traditional.py \
    -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gpt-5-mini-2025-08-07/validation/gold/zh_TW.jsonl \
    -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gpt-5-mini-2025-08-07/validation/gold/zh_TW-traditional.jsonl

python src/convert2traditional.py \
    -i /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gpt-5-mini-2025-08-07/validation/relik/zh_TW.jsonl \
    -o /home/lucamoroni/__Projects/ea-mt-eval-lrec/data/predictions/gpt-5-mini-2025-08-07/validation/relik/zh_TW-traditional.jsonl