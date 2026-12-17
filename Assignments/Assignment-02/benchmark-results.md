# Assignment 02 – Benchmark Results

## 1. Objective

Compare the performance of two LLM providers integrated into AI Agent Playground:

- Google Gemini 3.5 Flash Lite (Cloud)
- Ollama Gemma 3 4B (Local)

The comparison evaluates response reliability, structured JSON validity, response latency and usage cost.

## 2. Benchmark Methodology

### Test Environment

| Component | Configuration |
|---|---|
| Machine | Apple MacBook Air M4 |
| Operating System | macOS |
| Backend | Python / FastAPI |
| Cloud model | Gemini 3.5 Flash Lite |
| Local model | Ollama Gemma 3 4B |
| Local model quantization | Q4_K_M |
| Validation | Pydantic |
| Communication | Server-Sent Events (SSE) |

### Test Tasks

Three representative prompts were used:

| ID | Task | Evaluation focus |
|---|---|---|
| T1 | Explain AI agents and how they work. | Conceptual understanding |
| T2 | Explain the difference between supervised and unsupervised machine learning, with examples. | Technical explanation |
| T3 | Explain how an AI agent can use tools to plan and execute a multi-step task. Include an example. | Agent reasoning and explanation |

Each task was executed three times against each provider.

**Total requests: 18 (9 per provider).**

### Metrics

- **Success rate:** Percentage of requests completing successfully with a validated response.
- **Valid JSON rate:** Percentage of requests producing a response that passed Pydantic validation.
- **Latency:** Time from request initiation to completed, validated response.
- **Retries:** Number of retry events observed during execution.
- **Cost:** API charges, excluding local hardware and electricity costs.

## 3. Results

### Overall Comparison

| Metric | Gemini 3.5 Flash Lite | Ollama Gemma 3 4B |
|---|---:|---:|
| Total requests | 9 | 9 |
| Successful requests | 6 (66.7%) | 9 (100%) |
| Valid JSON responses | 6 (66.7%) | 9 (100%) |
| Average latency – all runs | 3.16 sec | 20.72 sec |
| Average latency – successful runs | 2.28 sec | 20.72 sec |
| Observed retry events | 4 | 0 |

Four API retry events were observed for Gemini, including one successful recovery. The remaining three requests failed after retry due to HTTP 503 high-demand errors.

### Task-wise Results

| Task | Gemini successful runs | Ollama successful runs |
|---|---:|---:|
| T1 | 2/3 | 3/3 |
| T2 | 2/3 | 3/3 |
| T3 | 2/3 | 3/3 |
| **Overall** | **6/9** | **9/9** |

### Cost Comparison

**Gemini**
- Tested using the Google AI Studio free tier.
- No API charge was recorded for this benchmark.
- Usage remains subject to applicable free-tier quotas and limits.

**Ollama**
- No per-request API charge.
- Inference executed locally.
- Electricity and hardware costs are excluded.

## 4. Observations

1. **Response latency:** Gemini was considerably faster than the locally hosted Gemma 3 4B model in this test.

2. **Reliability:** Ollama completed all nine benchmark requests successfully. Gemini encountered temporary HTTP 503 high-demand errors in three runs, which remained unsuccessful after the configured retry.

3. **Structured output:** All successful responses from both providers passed Pydantic validation.

4. **Local execution:** Ollama demonstrated that structured AI responses and streaming can be generated locally without depending on an external LLM API.

5. **Cloud versus local trade-off:** Gemini offered faster inference, while Ollama demonstrated consistent completion during this particular test session.

## 5. Limitations

- The benchmark used only three prompts and three runs per prompt.
- Results represent one testing session and one hardware configuration.
- Gemini's temporary service availability may have influenced its success rate.
- Model output quality was not evaluated through a separate human scoring process.
- Local electricity and hardware costs were not measured.
- Results should not be interpreted as a general performance ranking of the models.

## 6. Raw Benchmark Data

Run-level measurements are available in:

`backend/benchmark-results.csv`

The benchmark can be repeated using:

```bash
python benchmark.py
```

This generates a new CSV containing the latest measurements.

## 4. Gemini API Usage Evidence

The Google AI Studio usage dashboard for the selected seven-day period showed:

| Metric | Observed usage |
|---|---:|
| Total API requests | 49 |
| Input tokens | 1,213 |
| Output tokens | 6,811 |
| API tier | Free tier |

The dashboard also recorded HTTP 503 (Service Unavailable) and HTTP 404 (Not Found) errors during the development and testing period.

These figures include Gemini API activity across Assignment-02 development, integration testing and benchmarking. They are not limited to the final nine benchmark requests.

No API charges were incurred during this testing period under the Free Tier.
