import json
import csv
from collections import defaultdict

input_path = "data/references/validation/it_IT.jsonl"
output_path = "data/references/validation/annotation_it_IT.csv"

seen = defaultdict(set)
wikidata_id_counts = defaultdict(int)
rows = []

with open(input_path, "r", encoding="utf-8") as infile:
    for line in infile:
        item = json.loads(line)
        wikidata_id = item["wikidata_id"]
        entity_types = ";".join(item["entity_types"])
        for target in item["targets"]:
            mention = target["mention"]
            if mention not in seen[wikidata_id]:
                if seen[wikidata_id]:
                    # Already seen this wikidata_id with a different mention
                    wikidata_id_counts[wikidata_id] += 1
                    new_id = f"{wikidata_id}N{wikidata_id_counts[wikidata_id]}"
                else:
                    new_id = wikidata_id
                rows.append([new_id, entity_types, mention])
                seen[wikidata_id].add(mention)

with open(output_path, "w", encoding="utf-8", newline="") as outfile:
    writer = csv.writer(outfile)
    writer.writerow(["wikidata_id", "entity_types", "mention"])
    writer.writerows(rows)

