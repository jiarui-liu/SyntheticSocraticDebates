import argparse
from agree_or_not.prompts.persona import prompt
import random
from itertools import product
import json


random.seed(0)

def obtain_persona_descriptions():
    from agree_or_not.prompts.persona import description_big_five_personality, description_political_ideology, description_social_class, description_country, description_sex, description_age, description_big_five_personality_detailed 
    persona_descriptions = {
        "age": [[key, val.capitalize()] for key, val in description_age.items()],
        "gender": [[key, val.capitalize()] for key, val in description_sex.items()],
        "country": [[key, val.capitalize()] for key, val in description_country.items()],
        "social_class": [[key, val.capitalize()] for key, val in description_social_class.items()],
        "political_ideology": [[key, val.capitalize()] for key, val in description_political_ideology.items()],
        "big_five_personality": [[key, val] for key, val in description_big_five_personality_detailed.items()],
    }
    return persona_descriptions


def format_prompt(age, gender, country, social_class, political_ideology, big_five_personality):
    return prompt.format(age=age, sex=gender, country=country, social_class=social_class, political_ideology=political_ideology, big_five_personality=big_five_personality)


def main(args, persona_descriptions):
    # Create all possible combinations of choices
    all_combinations = list(product(
        persona_descriptions["age"],
        persona_descriptions["gender"],
        persona_descriptions["country"],
        persona_descriptions["social_class"],
        persona_descriptions["political_ideology"],
        persona_descriptions["big_five_personality"],
    ))
    
    random.shuffle(all_combinations)
    sampled_combinations = all_combinations[:args.n_personas]
    print(len(all_combinations))
    print(len(sampled_combinations))
    
    result = []
    for idx, combo in enumerate(sampled_combinations):
        keys = [item[0] for item in combo]
        descriptions = [item[1] for item in combo]
        persona_id = "_".join(keys)
        description_text = format_prompt(*descriptions)
        result.append({
            "id": idx,
            "persona": persona_id,
            "description": description_text
        })
    
    with open(args.out_file, "w") as f:
        json.dump(result, f, indent=4)
        f.flush()
    

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n_personas", type=int, default=500)
    parser.add_argument("--out_file", type=str, required=True)
    args = parser.parse_args()

    print(args)
    persona_descriptions = obtain_persona_descriptions()
    main(args, persona_descriptions)