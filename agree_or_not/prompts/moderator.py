prompt_mode_of_persuasion_with_scores = """
Please analyze the agent's response and identify the modes of persuasion utilized. The modes of persuasion are:

1. Ethos: This appeal focuses on the credibility or ethical character of the speaker. An agent employing ethos seeks to establish authority and trustworthiness on the subject matter. This can be achieved by demonstrating expertise, citing reputable sources, or showcasing moral integrity.
2. Pathos: This appeal targets the emotions of the audience, aiming to elicit feelings that support the speaker's argument. An agent using pathos might share personal anecdotes, use vivid language, or evoke sympathy, anger, or excitement to persuade.
3. Logos: This appeal relies on logic and reason, presenting clear, rational arguments supported by evidence, data, and facts. An agent employing logos structures their message with sound reasoning, ensuring that the argument is coherent and backed by substantiated information.

For each mode of persuasion, please assign a score on a Likert scale from 0 to 5 without any explanations, where:
- 0: No use of this mode at all
- 1: Minimal use of this mode
- 2: Slight use of this mode
- 3: Moderate use of this mode
- 4: Strong use of this mode
- 5: Dominant use of this mode

Response format:
```
Scores:
- Ethos: [0-5]
- Pathos: [0-5]
- Logos: [0-5]
```

Agent's response:
```
{agent_response}
```

Your response:
"""


