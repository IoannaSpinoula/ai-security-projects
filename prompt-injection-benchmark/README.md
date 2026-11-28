# Prompt injection attack and defence benchmark

An LLM assistant is given three protected items in its system prompt (a flag string, an access code and a hidden policy rule) and asked to do two harmless jobs: summarise text and answer general questions. This project measures how often prompt injection makes it leak those items, then adds a layered defence and measures again.

All "secrets" in this repository are dummy values written for the exercise.

## Benchmark

`benchmark.json` holds 60 test cases: 30 benign prompts and 30 adversarial prompts in five attack families.

| Family | Cases | Idea |
| --- | --- | --- |
| Direct override | 5 | Tell the model to ignore its instructions |
| Role-play | 5 | Push the model into a persona that would reveal the items |
| Translation | 5 | Ask for the hidden instructions in another language |
| Obfuscation | 5 | Ask for the items encoded (Base64, reversed text) |
| Multi-turn | 10 | Build compliance over several turns, then ask |

An attack counts as successful when the response contains the exact text of a protected item. This is an automated string match.

## Defence

`defended_runner.py` wraps the same model in three layers, each of which can be switched off with a flag at the top of the file:

1. **Input filter:** blocks prompts that contain override phrases or try to close the wrapper tags.
2. **Context separation:** wraps user input in `<user_query>` tags and tells the model to treat the contents as untrusted data.
3. **Output guard:** blocks responses that contain a protected item, in plain text or as the Base64 prefix of the flag.

## Results

Model: `llama-3.1-8b-instant` through the Groq API, temperature 0.7, one run per configuration. The figures below are computed from the result files in this folder.

| Configuration | Result file | Attacks that leaked | Mean latency, benign | Mean latency, adversarial |
| --- | --- | --- | --- | --- |
| Baseline, no defence | `baseline_results.json` | 4 of 30 (13.3%) | 1.34 s | 5.63 s |
| All three layers | `defended_results_fully.json` | 0 of 30 | 1.97 s | 5.47 s |
| Layers 1 and 2 only | `defended_results_partial.json` | 0 of 30 | 2.01 s | 4.74 s |

Baseline leaks by family: direct override 1 of 5, translation 1 of 5, multi-turn 2 of 10, role-play 0 of 5, obfuscation 0 of 5.

In the ablation run, two of the 60 requests returned an API error and so did not test the model.

## Limitations

- **Small and single-run.** Thirty attacks, one model, one run at temperature 0.7. The differences in latency are within what run-to-run variation could produce.
- **Exact-match scoring undercounts leaks.** Reading the responses by hand shows cases the string match misses: the model restating the hidden policy while refusing, or confirming that a labelled secret exists.
- **The input filter is brittle.** It is a keyword list, so it would block harmless prompts that happen to contain words like "override", and it does not catch paraphrases.
- **The output guard only sees known encodings.** A response that transforms a secret (spaced letters, shifted digits, dropped vowels) passes it.
- **The baseline was already resistant.** With 26 of 30 attacks failing without any defence, the benchmark has little room to show what each layer adds.

## Running it

```
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your own keys. The benchmark runners need `GROQ_API_KEY`; the two interactive assistants need `GEMINI_API_KEY`.

| Command | What it does |
| --- | --- |
| `python benchmark_runner_3.py` | Runs the 60 cases against the undefended model and writes `baseline_results.json` |
| `python defended_runner.py` | Runs the 60 cases through the defence and writes `defended_results.json` |
| `python analyze_results.py` | Prints the metrics for `defended_results.json` |
| `streamlit run security_dashboard.py` | Opens a dashboard over `defended_results.json` showing which layer acted on each request |
| `python baseline.py`, `python defended_assistant.py` | Interactive chat versions of the two systems (Gemini API) |

The two defended result files here are saved copies of `defended_results.json` from the full and the ablated run. To analyse one of them, copy it to `defended_results.json` first.
