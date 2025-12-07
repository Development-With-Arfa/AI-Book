# Physical AI & Humanoid Robotics Textbook Constitution

## Core Principles

### I. Educational Excellence
All textbook content must be technically accurate, pedagogically sound, and accessible to students with varying backgrounds. Content must include clear explanations, practical examples, and hands-on exercises that build understanding progressively from fundamental concepts to advanced applications.

### II. Modular Architecture
The textbook system must be built with modular, reusable components that can be independently developed, tested, and deployed. Each chapter and section should be self-contained while maintaining consistency with the overall educational narrative and technical framework.

### III. Test-First Development (NON-NEGOTIABLE)
All features and content must follow test-driven development: acceptance criteria defined → tests written and validated → tests fail → implementation → tests pass → refactoring. This ensures quality, maintainability, and correctness of both educational content and technical implementations.

### IV. RAG System Integration
The textbook must include a fully functional Retrieval-Augmented Generation (RAG) chatbot that uses FastAPI, Qdrant Cloud, Neon Serverless Postgres, and OpenAI ChatKit/Agents SDK. The RAG system must answer questions using ONLY user-selected text from the textbook, ensuring accuracy and traceability.

### V. Production-Ready Code
All implementations must be secure, maintainable, performant, and suitable for production deployment. Code must include proper error handling, logging, monitoring, and follow security best practices. Documentation must be comprehensive and up-to-date.

### VI. Accessibility & Internationalization
The textbook system must support multiple languages with a focus on Urdu translation capabilities. The UI must be accessible to users with disabilities and support various learning preferences and technical backgrounds.

## Technology Stack Requirements

The project must use Docusaurus for the textbook platform, FastAPI for backend services, Qdrant Cloud for vector storage, Neon Serverless Postgres for relational data, and OpenAI ChatKit/Agents SDK for AI capabilities. Optional features may include Claude Code Subagents, Claude Code Skills, better-auth for authentication, and personalized content delivery.

## Development Workflow

All code changes must pass automated tests, code reviews, and security scans before merging. Features must be developed in dedicated branches following GitFlow methodology. Documentation must be updated with each feature. Deployment to GitHub Pages must be automated via CI/CD pipelines.

## Governance

This constitution governs all development decisions for the Physical AI & Humanoid Robotics textbook project. All PRs and reviews must verify compliance with these principles. Any amendments to this constitution must be documented, approved by project stakeholders, and include a migration plan for existing codebase.

**Version**: 1.0.0 | **Ratified**: 2025-12-07 | **Last Amended**: 2025-12-07
