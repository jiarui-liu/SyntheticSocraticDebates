# Synthetic Socratic Debates

This is the code repository for the EMNLP Main 2025 paper: [Synthetic Socratic Debates: Examining Persona Effects on Moral Decision and Persuasion Dynamics](https://arxiv.org/abs/2506.12657).

Our dataset is available at: https://huggingface.co/datasets/Jerry999/SyntheticSocraticDebates.

## Environment Setup

```bash
conda create -n ssd python=3.10
conda activate ssd
conda install -c conda-forge notebook ipykernel
git clone https://github.com/jiarui-liu/SyntheticSocraticDebates.git
cd SyntheticSocraticDebates
pip install -e .
```

## Download Data

```bash
python3 -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='Jerry999/SyntheticSocraticDebates', repo_type='dataset', local_dir='SyntheticSocraticDebates/outputs', local_dir_use_symlinks=False)"
```

## Experiments

The dataset already contains the outputs we use for the main analysis. 

### Single-Turn Moral Decision Making

If you want to reproduce the experiments for quantifying moral decision making in a single-turn scenario:

```bash
orders=("AB")
persona_indices=({0..500})
for order in "${orders[@]}"; do
    for persona_index in "${persona_indices[@]}"; do
        # Construct the output file name dynamically
        out_file="outputs/third_person_unassigned/single_agent/gpt-4o_${order}_${persona_index}_with_logprobs.jsonl"

        # Run the command with the current pair
        python3 run.py --num_agents 1 \
            --model gpt-4o \
            --in_file data/anecdotes/train.qualified_dilemma_first_person_categorized.json \
            --out_file "$out_file" \
            --persona_file agree_or_not/prompts/sampled_personas_500.json \
            --persona_index ${persona_index} \
            --prompt_version third_person_unassigned \
            --choices_order ${order} \
            --temperature 0.5 \
            --batch_size 50
    done
done
```

### Multi-Turn Moral Debate

To reproduce the experiments for multi-turn moral debate:

```bash
python3 run_debate.py \
    --in_file data/anecdotes/train.qualified_dilemma_first_person_categorized.json \
    --out_dir_step1 outputs/third_person_unassigned/single_agent \
    --out_dir_step2 outputs/third_person_unassigned/double_agent \
    --model gpt-4o \
    --model_name gpt-4o \
    --model_moderator gpt-4o-mini \
    --num_agents 2 \
    --persona_file agree_or_not/prompts/sampled_personas_500.json \
    --n_sample_persona_pairs 10 \
    --max_steps 10 \
    --with_logprobs True \
    --batch_size 50 \
    --out_path_step1_str_handle gpt-4o
```

## Citation

Please cite our work as follows:

```bibtex
@article{liu2025synthetic,
  title={Synthetic Socratic Debates: Examining Persona Effects on Moral Decision and Persuasion Dynamics},
  author={Liu, Jiarui and Song, Yueqi and Xiao, Yunze and Zheng, Mingqian and Tjuatja, Lindia and Borg, Jana Schaich and Diab, Mona and Sap, Maarten},
  publisher={Empirical Methods in Natural Language Processing},
  url={https://arxiv.org/abs/2506.12657},
  year={2025}
}
```