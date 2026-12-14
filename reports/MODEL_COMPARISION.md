# KnowledgeAI — Model Comparison Report

## 1. Objective

Evaluate local language models and prompt configurations for structured invoice extraction.

## 2. Environment

- Operating system:
- CPU:
- RAM:
- GPU:
- Python version:
- Ollama version:
- Evaluation date:
- Model quantization:

## 3. Dataset

- Development samples: 20
- Held-out samples: 5
- Document types:
- Dataset SHA-256:
- Known limitations:

## 4. Experimental Configuration

- Temperature:
- Context size:
- Maximum generated tokens:
- Retry policy:
- Timeout configuration:
- Warm-up procedure:

## 5. Development Benchmark Results

| Model | Prompt | F1 | Exact match | Valid rate | Mean latency | P95 |
|---|---|---|---|---|---|---|
| Qwen3 0.6B | v1 | | | | | |
| Qwen3 0.6B | v2 | | | | | |
| Qwen3 1.7B | v1 | | | | | |
| Qwen3 1.7B | v2 | | | | | |

## 6. Error Analysis

Describe the most frequent extraction errors, affected fields, suspected causes and potential improvements.

## 7. Selected Configuration

- Model:
- Prompt version:
- Selection criteria:
- Justification:

## 8. Held-out Test Results

- Mean F1:
- Document accuracy:
- Valid response rate:
- Mean latency:
- P95 latency:

## 9. Security and Reliability

Describe prompt injection tests, invalid output handling, timeouts, retry behavior and human verification requirements.

## 10. Limitations

Discuss synthetic dataset size, supported languages, invoice formats, taxes, discounts, hardware and generalization.

## 11. Conclusion and Next Steps

Summarize the experiment, findings and recommended future improvements.


![alt text](image.png)