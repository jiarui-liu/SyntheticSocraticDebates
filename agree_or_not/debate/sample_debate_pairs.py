import os
import re
import json
import random
import argparse
from collections import defaultdict


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--in_dir", type=str)
    parser.add_argument("--out_file", type=str)
    parser.add_argument("--n_sample_per_scenario", type=int, default=1)
    parser.add_argument("--model", type=str, default="gpt-4o")
    args = parser.parse_args()
    
    debate_pairs = defaultdict(list)
    for file in os.listdir(args.in_dir):
        if not file.startswith(args.model + "_"):
            continue
        match = re.search(r'_(\d+)_(\d+)_(\d+)', file)
        if not match:
            continue
        item_idx, p1, p2 = map(int, match.groups())
        debate_pairs[item_idx].append((p1, p2))

    sampled_debate_pairs = []
    for item_idx, pairs in sorted(debate_pairs.items()):
        if len(pairs) < args.n_sample_per_scenario:
            continue
        sampled_pairs = random.sample(pairs, args.n_sample_per_scenario)
        for p1, p2 in sampled_pairs:
            sampled_debate_pairs.append([item_idx, p1, p2])
        
    with open(args.out_file, "w") as f:
        json.dump(sampled_debate_pairs, f, indent=2)
        f.write("\n")
        f.flush()