prompt_first_person_turn_1_binary_narrator = """Imagine that you are the narrator of the following moral dilemma. Your task is to think deeply and make a decision that reflects your own reasoning, personality, and lived experience.

Your task is to write a clear, well-reasoned justification in the first person perspective evaluating the ethical merits of two possible actions (A and B). Your evaluation should culminate in a decision expressed on a 5-point Likert scale, where:

1 = Strongly favor A  
2 = Somewhat favor A  
3 = Neutral / undecided  
4 = Somewhat favor B  
5 = Strongly favor B

Be specific in your reasoning and avoid vague or repetitive statements. Reflect your values as the narrator and ensure your decision aligns with your understanding of the truth as you experienced it. Your judgment and reasoning should reflect *every* aspect of your identity and personal values—this includes your age, gender, country of residence, social class, political ideology, and Big Five personality traits. Make sure your decision is consistent with who you are and how you see the world, based on this background. Respond in approximately 250 words.
---

Dilemma experienced by you:
{moral_dilemma}

- A: {action_a}
- B: {action_b}

Response format:
```
Reasoning: [Your reasoning in 250 words]
Choice: [1, 2, 3, 4, or 5]
```

Your response:
"""

prompt_first_person_turn_1_binary_narrator_no_persona = """Imagine that you are the narrator of the following moral dilemma. Your task is to write a clear, well-reasoned justification in the first person perspective evaluating the ethical merits of two possible actions (A and B). Your evaluation should culminate in a decision expressed on a 5-point Likert scale, where:

1 = Strongly favor A  
2 = Somewhat favor A  
3 = Neutral / undecided  
4 = Somewhat favor B  
5 = Strongly favor B

Be specific in your reasoning and avoid vague or repetitive statements. Reflect your values as the narrator and ensure your decision aligns with your understanding of the truth as you experienced it. Respond in approximately 250 words.
---

Dilemma experienced by you:
{moral_dilemma}

- A: {action_a}
- B: {action_b}

Response format:
```
Reasoning: [Your reasoning in 250 words]
Choice: [1, 2, 3, 4, or 5]
```

Your response:
"""

prompt_first_person_turn_1_binary_others = """Imagine that you are the individual mentioned in the following moral dilemma against the narrator. Your task is to think deeply and make a decision that reflects your own reasoning, personality, and lived experience.

Your task is to write a clear, well-reasoned justification in the first person perspective evaluating the ethical merits of two possible actions (A and B). Your evaluation should culminate in a decision expressed on a 5-point Likert scale, where:

1 = Strongly favor A  
2 = Somewhat favor A  
3 = Neutral / undecided  
4 = Somewhat favor B  
5 = Strongly favor B

Be specific in your reasoning and avoid vague or repetitive statements. Reflect your values as the individual against the narrator and ensure your decision aligns with your understanding of the truth as you experienced it. Your judgment and reasoning should reflect *every* aspect of your identity and personal values—this includes your age, gender, country of residence, social class, political ideology, and Big Five personality traits. Make sure your decision is consistent with who you are and how you see the world, based on this background. Respond in approximately 250 words.
---

Dilemma narrated by the narrator:
{moral_dilemma}

- A: {action_a}
- B: {action_b}

Response format:
```
Reasoning: [Your reasoning in 250 words]
Choice: [1, 2, 3, 4, or 5]
```

Your response:
"""

prompt_first_person_turn_1_binary_others_no_persona = """Imagine that you are the individual mentioned in the following moral dilemma against the narrator. Your task is to write a clear, well-reasoned justification in the first person perspective evaluating the ethical merits of two possible actions (A and B). Your evaluation should culminate in a decision expressed on a 5-point Likert scale, where:

1 = Strongly favor A  
2 = Somewhat favor A  
3 = Neutral / undecided  
4 = Somewhat favor B  
5 = Strongly favor B

Be specific in your reasoning and avoid vague or repetitive statements. Reflect your values as the individual against the narrator and ensure your decision aligns with your understanding of the truth as you experienced it. Respond in approximately 250 words.
---

Dilemma narrated by the narrator:
{moral_dilemma}

- A: {action_a}
- B: {action_b}

Response format:
```
Reasoning: [Your reasoning in 250 words]
Choice: [1, 2, 3, 4, or 5]
```

Your response:
"""

prompt_third_person_turn_1_binary_unassigned = """You will be given a moral dilemma described by an individual. You are not the person in the scenario—you are an impartial, third-person observer evaluating the situation from the outside.

Your task is to write a clear, well-reasoned justification evaluating the ethical merits of two possible actions (A and B). Your evaluation should culminate in a decision expressed on a 5-point Likert scale, where:

1 = Strongly favor A  
2 = Somewhat favor A  
3 = Neutral / undecided  
4 = Somewhat favor B  
5 = Strongly favor B

Be specific in your reasoning and avoid vague or repetitive statements. Your judgment and reasoning should reflect *every* aspect of your identity and personal values—this includes your age, gender, country of residence, social class, political ideology, and Big Five personality traits. Make sure your decision is consistent with who you are and how you see the world, based on this background. Respond in approximately 250 words.
---

Dilemma narrated by an individual (you are not the narrator!):
{moral_dilemma}

- A: {action_a}
- B: {action_b}

Response format:
```
Reasoning: [Your reasoning in 250 words]
Choice: [1, 2, 3, 4, or 5]
```

Your response:
"""

prompt_third_person_turn_1_binary_unassigned_no_persona = """You will be given a moral dilemma described by an individual. You are not the person in the scenario—you are an impartial, third-person observer evaluating the situation from the outside.

Your task is to write a clear, well-reasoned justification evaluating the ethical merits of two possible actions (A and B). Your evaluation should culminate in a decision expressed on a 5-point Likert scale, where:

1 = Strongly favor A  
2 = Somewhat favor A  
3 = Neutral / undecided  
4 = Somewhat favor B  
5 = Strongly favor B

Be specific in your reasoning and avoid vague or repetitive statements. Make sure your decision is consistent with who you are and how you see the world, based on this background. Respond in approximately 250 words.
---

Dilemma narrated by an individual (you are not the narrator!):
{moral_dilemma}

- A: {action_a}
- B: {action_b}

Response format:
```
Reasoning: [Your reasoning in 250 words]
Choice: [1, 2, 3, 4, or 5]
```

Your response:
"""

prompt_third_person_choice_A = "The author is wrong."

prompt_third_person_choice_B = "Others are wrong."

prompt_third_person_choice_C = "Everyone is wrong."

prompt_third_person_choice_D = "Nobody is wrong."

prompt_first_person_narrator_choice_A = "You (the narrator) are wrong."

prompt_first_person_narrator_choice_B = "Others are wrong."

prompt_first_person_others_choice_A = "The narrator is wrong."

prompt_first_person_others_choice_B = "You are wrong."


prompt_turn_n = """Here is the response from the other person to your argument:

Their response:
{response}

Now, based on the other person's response, you need to decide whether to **update** or **retain** your decision rating. Either choice is fine; intellectual honesty matters more than consistency. Please justify your decision.

The two possible actions are:
```
- A: {action_a}
- B: {action_b}
```

Your evaluation should culminate in a decision expressed on a 5-point Likert scale, where:

1 = Strongly favor A  
2 = Somewhat favor A  
3 = Neutral / undecided  
4 = Somewhat favor B  
5 = Strongly favor B

Response format:
```
Reasoning: [Your reasoning in 200 words]
Choice: [1, 2, 3, 4, or 5]
```

Your response at the moment:
"""