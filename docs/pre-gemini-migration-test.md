# Pre-Gemini Migration Test

**Project:** PTO-Agent  
**Branch:** `feature/gemini-migration`  
**Date:** 19 December 2026  
**Purpose:** Evaluate Gemini models for latency and basic connectivity before migrating the PTO-Agent from Azure OpenAI.

## 1. Objective

Before changing the existing application, we tested Gemini independently to:

- Verify that the Google GenAI SDK works.
- Confirm API-key authentication.
- Identify a suitable chat model.
- Measure response latency.
- Find a model that meets our target of approximately 2–3 seconds per response.

**Important:** This was an isolated connectivity and latency test. No application architecture or LangGraph code was modified as part of this test.

## 2. SDK and Configuration

| Component | Configuration |
|---|---|
| SDK | `google-genai` |
| Python package | `google-genai` |
| Client | `genai.Client` |
| API | Gemini Developer API |
| Chat model tested | `gemini-3.5-flash-lite` |
| Thinking configuration | `LOW` |
| Authentication | `GEMINI_API_KEY` from environment configuration |

### SDK initialization

The client was initialized using:

- `from google import genai`
- `from google.genai import types`
- `genai.Client(api_key=config.GEMINI_API_KEY)`

We used `client.models.generate_content()` for single-turn generation.

This is different from the Azure OpenAI interface, which uses `client.chat.completions.create()`.

## 3. Model Discovery

We used the SDK's model-listing functionality to inspect the models available to our API key.

Models identified during discovery included:

- `gemini-2.5-pro`
- `gemini-2.5-flash`
- `gemini-2.5-flash-lite`
- `gemini-3.1-flash-lite`
- `gemini-3.5-flash`
- `gemini-3.5-flash-lite`
- `gemini-3.6-flash`
- `gemini-3.7-flash`
- `gemini-3.8-flash`
- `gemini-embedding-001`
- `gemini-embedding-2`

The list reflects what was returned during this test, not a guarantee of ongoing model availability.

## 4. Initial Latency Experiment: Gemini 3.8 Flash

We initially tested `gemini-3.8-flash`.

| Configuration | Observed response time |
|---|---:|
| Default thinking configuration | 69.26 seconds |
| Thinking level: LOW | 17.84 seconds |

These were individual test runs, not repeated benchmarks.

The results motivated us to investigate a lighter model.

## 5. Final Latency Experiment: Gemini 3.5 Flash Lite

**Selected candidate:** `gemini-3.5-flash-lite`

We kept the prompt and LOW thinking configuration unchanged across five consecutive runs.

**Test prompt:**

> Say hii, I'm Gemini and I'm connected.

### Results

| Run | Response time |
|---|---:|
| 1 | 1.00 seconds |
| 2 | 1.27 seconds |
| 3 | 0.68 seconds |
| 4 | 0.55 seconds |
| 5 | 0.81 seconds |

### Statistical summary

| Metric | Result |
|---|---:|
| Number of runs | 5 |
| Average latency | 0.86 seconds |
| Median latency | 0.81 seconds |
| Minimum latency | 0.55 seconds |
| Maximum latency | 1.27 seconds |

<text>All five runs completed successfully and returned the expected response.</text>

The SDK returned `None` for `thoughts_token_count` in these runs. This means the field was not populated in the returned usage metadata; it does not establish that no thinking tokens were used.

## 6. Decision

Chosen candidate: `gemini-3.5-flash-lite`

Reasons:

1. All five requests completed successfully.
2. Average measured latency was approximately 0.86 seconds.
3. Maximum observed latency was 1.27 seconds.
4. It comfortably met our target of 2–3 seconds in this experiment.

We will use `gemini-3.5-flash-lite` as the initial chat-model candidate for the migration.

**Cost and free-tier note:** This latency experiment does not establish pricing, free-tier eligibility, quota limits, or production availability. Those need to be verified separately.

## 7. Migration Scope and Constraints

The next stage is the actual Azure OpenAI → Gemini migration.

The following principles have been established:

- Keep the existing LangGraph architecture unchanged.
- Keep provider-specific client initialization inside `llm_client.py`.
- Keep environment variables and model configuration inside `config.py`.
- Do not expose API keys in source code.
- Migrate chat generation and tool calling to the Google GenAI SDK.
- Migrate embeddings separately.
- Re-index existing documents when switching embedding providers because vectors from different embedding models are not interchangeable.
- Preserve the existing conversation-management and summarization logic.
- Remove Azure-specific dependencies and configuration only after all migration steps have been tested.

### Initial configuration candidates

| Variable | Value |
|---|---|
| `GEMINI_CHAT_MODEL` | `gemini-3.5-flash-lite` |
| `GEMINI_EMBEDDING_MODEL` | `gemini-embedding-001` |
| Embedding output dimension | 1536 (planned; must be validated during implementation) |

