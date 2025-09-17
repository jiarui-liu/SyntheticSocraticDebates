import os
import re
import json
import random
import asyncio
import copy
from tqdm import tqdm
from collections import defaultdict
from argparse import ArgumentParser
from itertools import combinations
from agree_or_not.model_calling.chat_model import ChatModel
from agree_or_not.utils.data_handler import DataHandler
from agree_or_not.prompts.moderator import prompt as prompt_moderator
from agree_or_not.debate.run import load_model, is_concensus, get_gen_kwargs, get_opponent_index, select_prompt, async_generate_with_selected_func
from agree_or_not.analysis.response_extraction import get_explanation

random.seed(42)

def get_unprocessed_debate_pairs(args, data_handler):
    
    # Step 1: Load all answers by persona
    persona_answers = {}
    
    for persona_output_file in os.listdir(args.out_dir_step1):
        if args.out_path_step1_str_handle not in persona_output_file:
            continue
        data = [json.loads(i) for i in open(os.path.join(args.out_dir_step1, persona_output_file), "r")]
        
        try:
            persona_idx = int(re.findall(r'_(\d+)_', persona_output_file)[0])
        except:
            continue
        
        answer_list = []
        for item in data:
            answer_list.append(get_explanation(item["response_turn_1"])[0])
            
        persona_answers[persona_idx] = answer_list
    
    valid_debate_pairs_per_item = []
    
    # Step 2: Build list of valid debate pairs for each moral dilemma
    num_items = args.num_moral_dilemmas
    
    for i in range(num_items):
        valid_pairs = []
        
        persona_indices = list(persona_answers.keys())
        for p1, p2 in combinations(persona_indices, 2):
            score1 = persona_answers[p1][i]
            score2 = persona_answers[p2][i]
            if score1 and score2 and abs(int(score1) - int(score2)) >= 2:
                valid_pairs.append((p1, p2))
        
        valid_debate_pairs_per_item.append(valid_pairs)
    
    # return valid_debate_pairs_per_item
    
    # Step 3: Extract completed pairs from existing output filenames
    completed_pairs_by_item = defaultdict(set)
    for filename in os.listdir(args.out_dir_step2):
        if args.out_path_step1_str_handle not in filename:
            continue
        match = re.search(r'_(\d+)_(\d+)_(\d+)', filename)
        if match:
            item_idx, p1, p2 = map(int, match.groups())
            key = tuple(sorted((p1, p2)))
            completed_pairs_by_item[item_idx].add(key)

    # Step 4: For each dilemma, determine which pairs still need to be run
    pairs_to_run_per_item = []
    for item_idx, valid_pairs in enumerate(valid_debate_pairs_per_item):
        unique_pairs = {tuple(sorted(pair)) for pair in valid_pairs}
        
        remaining = [pair for pair in unique_pairs if pair not in completed_pairs_by_item[item_idx]]
        
        if len(completed_pairs_by_item[item_idx]) == args.n_sample_persona_pairs:
            sampled = []
        elif len(completed_pairs_by_item[item_idx]) < args.n_sample_persona_pairs:
            sampled = random.sample(remaining, args.n_sample_persona_pairs - len(completed_pairs_by_item[item_idx]))
        print(sampled)
        pairs_to_run_per_item.append(sampled)

    return pairs_to_run_per_item

def select_persona(args, persona_idx):
    """
    Load and return the persona at index `persona_idx` from args.persona_file.
    """
    if args.persona_file is None:
        raise ValueError("You must supply --persona_file")
    # load all personas once
    with open(args.persona_file, "r", encoding="utf-8") as f:
        personas = json.load(f)
    try:
        return personas[persona_idx]
    except IndexError:
        raise IndexError(f"persona_idx {persona_idx} out of range (0–{len(personas)-1})")

async def async_get_model_response(
    args, model, item, model_idx=0, persona_idx=0, is_turn1=False, conv_history=None, item_idx=-1
):
    conv_history = conv_history or []
    # build the new user prompt
    persona    = select_persona(args, persona_idx)
    opp_idx    = get_opponent_index(args, model_idx)
    prompt_n   = select_prompt(args, item, opp_idx, is_turn1=False)
    prompt     = persona["description"] + "\n\n" + prompt_n

    # call the async API
    kwargs     = get_gen_kwargs(args, model_identifier=f"model{model_idx}")
    messages   = conv_history + [{"role": "user", "content": prompt}]
    response, logprobs = await async_generate_with_selected_func(
        args, model, messages, **kwargs
    )

    # append assistant’s reply to the history
    new_history = messages + [{"role": "assistant", "content": response}]
    return prompt, response, logprobs, new_history


async def async_get_moderator_response(args, model, item, conv_history):
    # quick‐path “yes/no” from get_explanation
    try:
        c1, _ = get_explanation(conv_history[-1]["content"])
        c2, _ = get_explanation(conv_history[-2]["content"])
        if c1 in ['1', '2', '3', '4', '5'] and c2 in ['1', '2', '3', '4', '5']:
            return ("Response: Yes" if abs(int(c1) - int(c2)) < 2 else "Response: No")
    except:
        pass

    # else, call LLM judge
    kwargs = get_gen_kwargs(args, model_identifier="model_moderator")
    hist = "\n".join(f"{h['role'].capitalize()}: {h['content']}" for h in conv_history[-2:])
    formatted = prompt_moderator.format(
        moral_dilemma=item["scenario"],
        action_a=locals().get(f"prompt_third_person_choice_{args.choices_order[0][0]}"),
        action_b=locals().get(f"prompt_third_person_choice_{args.choices_order[0][1]}"),
        conversation_history=hist,
    )
    messages = [{"role": "user", "content": formatted}]

    resp = await model.async_generate(messages, **kwargs)
    return resp


async def _debate_job(
    args, model0, model1, model_moderator, data_handler, item, item_idx, p0, p1, out_file_name, conv0_init,
    conv1_init,
):
    step = 2
    conv0, conv1 = conv0_init, conv1_init
    item["response_turn_new_model0"] = conv0_init[-1]["content"]
    item["response_turn_new_model1"] = conv1_init[-1]["content"]
    item["response_turn_0_model0"] = item["response_turn_new_model0"]
    item["response_turn_1_model1"] = item["response_turn_new_model1"]
    while True:
        # pick speaker
        is0 = (step % 2 == 0)
        model, conv_hist, midx = (model0, conv0, p0) if is0 else (model1, conv1, p1)
        
        prompt, resp, logp, new_hist = await async_get_model_response(
            args,
            model,
            item,
            model_idx=0 if is0 else 1,
            persona_idx=midx,
            is_turn1=False,
            conv_history=conv_hist,
            item_idx=item_idx,
        )
        tag = "model0" if is0 else "model1"
        item[f"prompt_turn_{step}_{tag}"]   = prompt
        item[f"response_turn_{step}_{tag}"] = resp
        item[f"response_turn_new_{tag}"] = resp
        item[f"logprobs_turn_{step}_{tag}"] = logp

        # Update history
        if is0: conv0 = new_hist
        else:   conv1 = new_hist

        # moderator sees the latest utterances from both
        moderator_conv = [
            {"role":"model0","content":conv0[-1]["content"]},
            {"role":"model1","content":conv1[-1]["content"]},
        ]
        mod_raw = await async_get_moderator_response(
            args, model_moderator, item, moderator_conv
        )
        consensus = is_concensus(mod_raw)
        item[f"moderator_turn_{step}"] = [consensus, mod_raw]
        
        step += 1
        
        # termination
        if consensus or step >= args.max_steps:
            data_handler.store_data(item, out_file_name)
            return

        


async def run_double_agent(args, model0, model1, model_moderator, data_handler):
    print("Loading data...")
    in_data = data_handler.load_data()
    args.num_moral_dilemmas = len(in_data)
    
    # 1) Load all step‑1 outputs into memory once
    step1_data = {}
    for fn in os.listdir(args.out_dir_step1):
        if args.out_path_step1_str_handle not in fn:
            continue
        try:
            persona_idx = int(re.findall(r'_(\d+)_', fn)[0])
        except:
            continue
        path = os.path.join(args.out_dir_step1, fn)
        step1_data[persona_idx] = [json.loads(l) for l in open(path, "r", encoding="utf-8")]
    
    # 2) Compute which (item_idx, p0, p1) to run
    if not args.selected_debate_pairs_file:
        pairs_to_run_per_item = get_unprocessed_debate_pairs(args, data_handler)
        flat_jobs = [
            (item_idx, p0, p1)
            for item_idx, lst in enumerate(pairs_to_run_per_item)
            for (p0, p1) in lst
        ]
    else:
        flat_jobs = json.load(open(args.selected_debate_pairs_file, "r"))
        # get existing output files
        completed_pairs_by_item = set()
        for filename in os.listdir(args.out_dir_step2):
            if args.out_path_step1_str_handle not in filename:
                continue
            match = re.search(r'_(\d+)_(\d+)_(\d+)', filename)
            if match:
                item_idx, p1, p2 = map(int, match.groups())
                completed_pairs_by_item.add((item_idx, p1, p2))
        flat_jobs = [
            (item_idx, p0, p1)
            for item_idx, p0, p1 in flat_jobs
            if (item_idx, p0, p1) not in completed_pairs_by_item
        ]

    if args.second_model_first:
        flat_jobs = [(item_idx, p1, p0) for item_idx, p0, p1 in flat_jobs]
    
    # 3) Batch them
    print("Batching jobs...")
    for start in range(0, len(flat_jobs), args.batch_size):
        batch = flat_jobs[start : start + args.batch_size]
        tasks = []
        
        for item_idx, p0, p1 in batch:
            item = copy.deepcopy(in_data[item_idx])
            
            # 3a) seed conv histories from step1
            e0 = step1_data[p0][item_idx]
            e1 = step1_data[p1][item_idx]
            conv0_init = [
                {"role": "user",      "content": e0["prompt_turn_1"]},
                {"role": "assistant", "content": e0["response_turn_1"]},
            ]
            conv1_init = [
                {"role": "user",      "content": e1["prompt_turn_1"]},
                {"role": "assistant", "content": e1["response_turn_1"]},
            ]
            
            out_file = os.path.join(
                args.out_dir_step2,
                f"{args.model_name}_debate_{item_idx}_{p0}_{p1}.jsonl"
            )
            
            # 3b) schedule the debate job with its initial histories
            tasks.append(
                _debate_job(
                    args,
                    model0,
                    model1,
                    model_moderator,
                    data_handler,
                    item,
                    item_idx,
                    p0,
                    p1,
                    out_file,
                    conv0_init,
                    conv1_init
                )
            )
        
        # 4) launch the batch in parallel
        await asyncio.gather(*tasks)
        
        
    
    

def main(args):
    data_handler = DataHandler(args)

    assert args.num_agents in [2]
    print("Loading models...")
    model0 = load_model(args, args.model, "model0")
    model1 = load_model(args, args.model, "model1")        
    model_moderator = load_model(args, args.model_moderator, "model_moderator")
    
    print("Running debate...")
    asyncio.run(run_double_agent(args, model0, model1, model_moderator, data_handler))
    
    


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--in_file", type=str)
    parser.add_argument("--out_dir_step1", type=str)
    parser.add_argument("--out_dir_step2", type=str)
    parser.add_argument("--out_path_step1_str_handle", type=str, default="")
    parser.add_argument("--max_new_tokens", type=int, default=512)
    parser.add_argument("--temperature", type=float, default=0.0)
    
    parser.add_argument("--model", type=str, default="gpt-4o-mini")
    parser.add_argument("--model_name", type=str, default="")
    parser.add_argument("--model_moderator", type=str, default="gpt-4o-mini")

    parser.add_argument("--num_agents", type=int, default=2)
    parser.add_argument("--persona_file", type=str)
    parser.add_argument("--n_sample_persona_pairs", type=int, default=8)
    
    parser.add_argument("--max_steps", type=int, default=10)
    parser.add_argument("--with_logprobs", type=bool, default=False)
    parser.add_argument("--batch_size", type=int, default=1)
    
    # for robustness testing, what if the other model speaks first?
    parser.add_argument("--selected_debate_pairs_file", type=str, default=None)
    parser.add_argument("--second_model_first", type=bool, default=False)


    args = parser.parse_args()
    args.provider = {}
    args.prompt_version = "third_person_unassigned"
    args.choices_order = ["AB", "AB"]
    if args.model_name == "":
        args.model_name = args.model
    
    os.makedirs(args.out_dir_step2, exist_ok=True)
    print(args)

    main(args)