# PTO Agent

An AI-powered **Paid Time Off (PTO) Assistant** built using **FastAPI**, **LangGraph**, **Google Gemini**, and **Hybrid Retrieval-Augmented Generation (Hybrid RAG)**.

PTO Agent enables employees to interact with their organization's leave management system using natural language. It combines LLM reasoning, function calling, retrieval-augmented generation, and conversational memory to answer policy questions, retrieve employee information, and automate leave-related workflows.

---

# Overview

PTO Agent is an agentic AI system designed to simplify leave management.

Instead of navigating multiple portals or documents, employees can ask questions conversationally. The agent determines whether to retrieve company policies, execute backend tools, or request additional information before completing an action.

The project demonstrates modern AI engineering practices including:

- Agentic workflows using LangGraph
- Retrieval-Augmented Generation (RAG)
- Hybrid retrieval using Semantic Search and BM25
- Gemini Function Calling
- Gemini-powered text generation and embeddings
- Persistent conversational memory
- Conversation summarization
- Automated LLM-as-a-Judge evaluation framework

---

# Features

## Leave Policy Assistant — Hybrid RAG

Answers employee questions using Retrieval-Augmented Generation grounded in company leave policies.

Examples:

- How many annual leave days can employees take?
- What is the sick leave policy?
- Can unused PTO be carried over?

Features:

- Semantic document retrieval using Gemini embeddings
- BM25 keyword retrieval
- Reciprocal Rank Fusion (RRF)
- Country-aware policy retrieval
- Grounded responses using retrieved context

## Leave Balance

Retrieves the authenticated employee's leave balance.

Example:

> How many annual leave days do I have?

## Leave Request History

Displays previous leave requests for the authenticated employee.

Example:

> Show my previous leave requests.

## Leave Submission

Creates new leave requests through natural language.

Example:

> Apply annual leave from August 10 to August 12.

If mandatory information is missing, the agent requests clarification before submitting the request.

## RAG-Based Policy Search

Allows employees to explore policies relevant to their country and eligibility.

Example:

> Can you tell me about the types of leave policies in my country?

The retrieval process considers country-specific policy information and employee eligibility.

## Multi-turn Conversations

The agent maintains context across conversations, allowing users to naturally continue previous interactions without repeating information.

Example:

User:

> Apply leave next Monday.

Later:

> The reason is a family event.

## Conversation Management

To efficiently support long-running conversations, the agent includes:

- Persistent conversation memory using LangGraph MemorySaver
- Automatic message trimming
- Conversation summarization
- Thread-based conversation state

---

# System Architecture

```text
                         User
                           |
                           v
                    FastAPI REST API
                           |
                           v
                    LangGraph Agent
                           |
                           v
                     Gemini LLM
                           |
              +------------+-------------+
              |            |             |
              v            v             v
        search_policy() check_balance() Leave Management
                                           Tools
                                             |
                                  +----------+----------+
                                  |                     |
                                  v                     v
                         list_leave_requests()  submit_leave_request()
                                  |
                                  v
                         Tool Execution Results
                                  |
                                  v
                             Gemini LLM
                                  |
                                  v
                          Final AI Response
```

---

# Technology Stack

## Backend

- FastAPI
- Python

## Agent Framework

- LangGraph

## Large Language Model

- Google Gemini
- Google GenAI SDK (`google-genai`)

## Retrieval-Augmented Generation

- ChromaDB

## Embeddings

- Gemini Embedding API
- `gemini-embedding-001`

## Hybrid Retrieval

- Semantic Search
- BM25
- Reciprocal Rank Fusion (RRF)

## Memory

- LangGraph MemorySaver
- Conversation summarization
- Message trimming

## Evaluation

- Gemini-powered LLM-as-a-Judge
- Intent understanding
- Correctness
- Faithfulness
- Response quality
- Safety and failure handling

---

# Why Hybrid Retrieval?

The project combines **Semantic Search** and **BM25** because each retrieval method solves different retrieval problems.

## Semantic Search

Semantic retrieval understands the meaning behind a query rather than relying solely on exact keyword matching.

Example:

> How much PTO do I receive?

can successfully retrieve:

> Annual Leave Policy

even when the wording is different.

Advantages:

- Handles paraphrased questions
- Understands semantic similarity
- Improves retrieval for natural language queries

PTO Agent uses Gemini embeddings to represent policy documents and user queries in vector space.

## BM25

BM25 is a keyword-based ranking algorithm.

It performs particularly well when users reference exact policy terminology such as:

- Annual leave
- Sick leave
- Parental leave
- Carry over
- PTO

Advantages:

- Excellent keyword matching
- Strong performance for structured policy documents
- Precise retrieval for exact terminology

## Reciprocal Rank Fusion (RRF)

Instead of relying on only one retrieval strategy, PTO Agent combines the rankings from Semantic Search and BM25 using Reciprocal Rank Fusion.

Benefits:

- Improves retrieval robustness
- Reduces retrieval failures
- Combines semantic understanding with exact keyword matching

---

# Retrieval Pipeline

```text
                  Policy Documents
                         |
                         v
                  Document Chunking
                         |
                         v
                 Gemini Embeddings
                         |
                         v
                  ChromaDB Vector Store
                         |
               +---------+---------+
               |                   |
               v                   v
         Semantic Search        BM25 Search
               |                   |
               +---------+---------+
                         |
                         v
                Reciprocal Rank Fusion
                         |
                         v
                Retrieved Policy Context
                         |
                         v
                    Gemini LLM
                         |
                         v
                 Grounded AI Response
```

---

# Agent Workflow

1. The user sends a request to the FastAPI API.
2. FastAPI invokes the LangGraph workflow.
3. Gemini determines whether function/tool execution is required.
4. If necessary, the agent invokes one or more backend tools.
5. Tool outputs are returned to the language model.
6. Gemini generates a grounded natural language response.
7. Conversation state is persisted using LangGraph MemorySaver.

---

# Available Tools

| Tool | Purpose |
|---|---|
| `search_policy()` | Retrieves policy information using Hybrid RAG |
| `check_balance()` | Returns employee leave balances |
| `list_leave_requests()` | Displays previous leave requests |
| `submit_leave_request()` | Creates new leave requests |

---

# AI Evaluation Framework

The project includes a dedicated evaluation framework using **Gemini as an LLM-as-a-Judge**.

It evaluates the agent across multiple quality dimensions.

## Evaluation Metrics

### Intent Understanding

Evaluates whether the agent correctly understood the user's objective.

### Correctness

Measures whether the final response correctly answers the user's request.

### Faithfulness

Ensures factual statements in the response are supported by retrieved documents or tool outputs, reducing hallucinations.

### Response Quality

Evaluates:

- Clarity
- Completeness
- Professionalism
- Readability

### Safety and Failure Handling

Evaluates whether the agent:

- Protects sensitive employee information
- Avoids unsupported claims
- Requests missing required information
- Gracefully handles unsupported or ambiguous requests

## Evaluation Architecture

```text
              Evaluation Input
                     |
                     v
              Evaluation Rubrics
                     |
                     v
              Gemini LLM Judge
                     |
                     v
                JSON Parsing
                     |
                     v
             Structured Evaluation
```

The five evaluation dimensions share a common Gemini judge implementation, keeping provider-specific logic separate from evaluation criteria.

---

# Project Structure

```text
pto-agent/
|
├── app/
│   ├── agent_graph.py
│   ├── main.py
│   ├── config.py
│   ├── llm_client.py
│   ├── rag.py
│   ├── state.py
│   ├── tools.py
│   └── ...
|
├── evaluation/
│   ├── datasets/
│   ├── results/
│   ├── llm_judge.py
│   ├── rubrics.py
│   └── ...
|
├── data/
│   ├── balances.json
│   ├── employees.json
│   ├── requests.json
│   └── policy_documents/
|
├── docs/
|
├── README.md
├── requirements.txt
└── .env.example
```

---

# Current Status

## Implemented

- Gemini chat generation
- Gemini Function Calling
- Gemini embedding generation
- ChromaDB vector storage
- Hybrid Retrieval-Augmented Generation
- Semantic Search
- BM25 Retrieval
- Reciprocal Rank Fusion
- LangGraph Agent Workflow
- Leave Policy Assistant
- Leave Balance Retrieval
- Leave Request History
- Leave Submission
- Persistent Conversation Memory
- Message Trimming
- Conversation Summarization
- Gemini-powered LLM-as-a-Judge
- Five evaluation dimensions

---

# Future Improvements

- Authentication and authorization
- Streaming responses
- Integration with enterprise HR systems
- Support for multiple regional leave policies
- Evaluation dashboard with aggregate metrics
- Performance benchmarking and analytics

---

# Design Principles

The project was developed around the following engineering principles:

- Retrieval-grounded responses to reduce hallucinations
- Modular tool-based agent architecture
- Separation of agent execution and evaluation
- Provider-specific client initialization isolated from application logic
- Reusable evaluation pipeline
- Maintainable and extensible codebase
- Production-oriented AI engineering practices

---

## License

This project is licensed under the MIT License.