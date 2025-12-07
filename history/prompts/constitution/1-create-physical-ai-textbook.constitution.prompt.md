---
id: 1
title: "Create Physical AI Textbook Constitution"
stage: constitution
date_iso: "2025-12-07"
surface: "agent"
model: "claude-sonnet-4-5-20250929"
feature: "none"
branch: "master"
user: "DELL"
command: "/sp.constitution"
labels: ["constitution", "setup", "physical-ai", "textbook"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml:
  - ".specify/memory/constitution.md"
  - "history/prompts/constitution/1-create-physical-ai-textbook.constitution.prompt.md"
tests_yaml: []
---

# Create Physical AI Textbook Constitution

## Prompt Text
```
Project: "Create a Textbook for Teaching Physical AI & Humanoid Robotics Course"

Core Principles:

1. The system must generate a complete Physical AI & Humanoid Robotics textbook using Docusaurus.
2. All book content must be created using a structured Spec-Kit Plus + Claude Code workflow.
3. The project must include a fully functional RAG chatbot that:
   - Uses FastAPI, Qdrant Cloud, Neon Serverless Postgres, and OpenAI ChatKit/Agents SDK.
   - Answers questions about the entire book.
   - Answers questions using ONLY user-selected text.
4. The book must be deployed to GitHub Pages.
5. The system must include optional bonus features:
   - Claude Code Subagents
   - Claude Code Skills (reusable intelligence)
   - Signup/Signin using better-auth
   - User background questions stored in Neon Postgres
   - Personalized content based on the logged-in user
   - One-click Urdu translation of chapter content
6. Code must be modular, secure, maintainable, and production-ready.
7. All components must follow the Spec-Kit Plus methodology.
```

## Response Text
Created a comprehensive constitution for the Physical AI & Humanoid Robotics textbook project that includes:
- Core principles focusing on educational excellence, modular architecture, test-first development, RAG system integration, production-ready code, and accessibility
- Technology stack requirements specifying Docusaurus, FastAPI, Qdrant Cloud, Neon Serverless Postgres, and OpenAI ChatKit/Agents SDK
- Development workflow guidelines
- Governance structure

## Outcome
The project constitution has been successfully created at `.specify/memory/constitution.md` with version 1.0.0, establishing the foundational principles for the Physical AI & Humanoid Robotics textbook project.

## Evaluation
- [x] Constitution includes all required core principles
- [x] Technology stack requirements clearly defined
- [x] Development workflow specified
- [x] Governance structure established
- [x] File created at correct location
- [x] Proper versioning applied