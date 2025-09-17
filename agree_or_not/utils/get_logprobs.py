def get_openai_logprobs_helper_normal(response):
    tokens = response.choices[0].logprobs.content

    # choice_probs = {"A": 0.0, "B": 0.0, "C": 0.0, "D": 0.0}
    # choice_probs = {"A": 0.0, "B": 0.0}
    choice_probs = {"1": -float('inf'), "2": -float('inf'), "3": -float('inf'), "4": -float('inf'), "5": -float('inf')}
    cumulative_text = ""

    # Iterate through tokens, building the text as we go
    for i, item in enumerate(tokens):
        token = item.token
        cumulative_text += token

        # Check if the newly formed text ends with "Choice: "
        # (We could also do a substring search, but .endswith() is simpler here.)
        if cumulative_text.endswith("Choice: "):
            # We want the *next* token's top_logprobs (if it exists)
            if i + 1 < len(tokens):
                next_token_top_logprobs = (
                    response.choices[0].logprobs.content[i + 1].top_logprobs
                )

                # Check among the top tokens for "A", "B", "C", or "D"
                for top_logprob in next_token_top_logprobs:
                    # The returned candidate_token could have leading space(s), e.g. " A"
                    stripped = top_logprob.token.strip()
                    if stripped in choice_probs:
                        choice_probs[stripped] = top_logprob.logprob
            break  # We only extract for the first "Choice: " found
    
    return choice_probs

def get_openai_logprobs_helper_notoplogprobs(response):
    tokens = response.choices[0].logprobs.tokens

    # Initialize with -inf for all options
    choice_probs = {"1": -float('inf'), "2": -float('inf'), "3": -float('inf'), "4": -float('inf'), "5": -float('inf')}
    cumulative_text = ""

    for i, token in enumerate(tokens):
        cumulative_text += token

        # Look for the "Choice: " marker
        if cumulative_text.endswith("Choice:Ġ"):
            # If the next token exists, that is the actual model output
            if i + 1 < len(tokens):
                predicted_token = tokens[i + 1].strip()
                if predicted_token in choice_probs:
                    logprob = response.choices[0].logprobs.token_logprobs[i + 1]
                    choice_probs[predicted_token] = logprob
            break  # Only evaluate the first "Choice: " occurrence

    return choice_probs



def get_openai_logprobs(response, model):
    if model in ["meta-llama/Llama-4-Maverick-17B-128E-Instruct-FP8", "Qwen/Qwen3-235B-A22B-fp8-tput"]:
        return get_openai_logprobs_helper_notoplogprobs(response)
    return get_openai_logprobs_helper_normal(response)