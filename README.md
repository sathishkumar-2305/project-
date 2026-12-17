# MCQ Quiz Generator from Question Bank (AI-30)

## Run
    pip install -r requirements.txt
    cp .env.example .env      # add your key
    streamlit run app.py

## Problem and Dataset Source
Trainers need quizzes from short topic-wise facts. Dataset: synthetic, `data/topic_facts.csv`, made by `generate_data.py`.
It includes one deliberately false fact (TCP connectionless) for the contradiction test. Remove it before real use.

## AI Workflow and Prompts
pandas filters facts, one Groq call per fact, Python validates the JSON, options are shuffled. Prompts: `prompts/prompts.md`.

## Model Used
openai/gpt-oss-20b via Groq API

## Test Results
TODO: summary of test-log.md, and generated / rejected counts.

## Improvement and Re-test
TODO: version 1 vs version 2 rejection rate, and whether it helped.

## Responsible AI Checks
TODO: expert review of 10 questions (expert-review.md). No real personal data is used.
Checks cannot prove distractors are wrong or that a fact is true.

## Live App Link
TODO
