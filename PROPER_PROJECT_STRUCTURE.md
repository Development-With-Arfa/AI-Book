# Physical AI & Humanoid Robotics Textbook - Proper Project Structure

## Overview
This document outlines the proper project structure for the Physical AI & Humanoid Robotics Textbook project with a single src folder containing both frontend and backend components.

## Complete Directory Structure

```
physical-ai-textbook/
├── .env                           # Environment variables
├── .gitignore                     # Git ignore rules
├── README.md                      # Project documentation
├── package.json                   # Root package configuration
├── CLAUDE.md                      # Claude Code rules (from original project)
├── PROJECT_STRUCTURE.md           # Previous structure documentation
├── PROJECT_STRUCTURE_FINAL.md     # Previous final structure
├── PROPER_PROJECT_STRUCTURE.md    # This file
├── specs/                         # Project specifications
│   └── textbook/
│       ├── spec.md                # Project specification
│       ├── plan.md                # Implementation plan
│       └── tasks.md               # Task breakdown
├── history/                       # Prompt History Records
│   └── prompts/
│       ├── constitution/
│       │   └── 1-create-physical-ai-textbook.constitution.prompt.md
│       └── textbook/
│           ├── 1-create-textbook-specification.spec.prompt.md
│           ├── 1-create-textbook-implementation-plan.plan.prompt.md
│           └── 1-create-textbook-task-list.tasks.prompt.md
├── modules/                       # Specialized modules
│   ├── textbook/                  # Textbook module
│   │   └── claude.md              # Textbook module specifications
│   ├── content-generation/        # Content generation module
│   │   └── claude.md              # Content generation module specifications
│   └── ai-integration/            # AI integration module
│       └── claude.md              # AI integration module specifications
├── Book/                          # Main textbook application
│   ├── src/                       # Source code for the textbook
│   │   ├── frontend/              # Docusaurus-based textbook frontend
│   │   │   ├── docs/              # Textbook content
│   │   │   │   └── intro.md       # Introduction document
│   │   │   ├── src/               # Custom components
│   │   │   │   ├── components/    # React components
│   │   │   │   ├── pages/         # Custom pages
│   │   │   │   ├── theme/         # Custom theme
│   │   │   │   └── css/
│   │   │   │       └── custom.css # Custom styles
│   │   │   ├── static/            # Static assets
│   │   │   ├── docusaurus.config.js # Docusaurus configuration
│   │   │   ├── sidebars.js        # Navigation sidebar
│   │   │   └── package.json       # Frontend dependencies
│   │   └── backend/               # FastAPI backend
│   │       ├── api/               # API implementation
│   │       │   ├── main.py        # Main FastAPI application
│   │       │   ├── routes/        # API routes
│   │       │   │   ├── rag.py     # RAG system routes
│   │       │   │   ├── auth.py    # Authentication routes
│   │       │   │   └── translation.py # Translation routes
│   │       │   ├── models/        # Data models (to be implemented)
│   │       │   ├── services/      # Business logic (to be implemented)
│   │       │   ├── utils/         # Utility functions (to be implemented)
│   │       │   └── config/        # Configuration (to be implemented)
│   │       └── requirements.txt   # Backend dependencies
├── blog/                          # Blog content (if needed)
├── static/                        # Static files
├── docusaurus.config.ts           # Docusaurus config (TypeScript)
├── package.json                   # Docusaurus project config
├── package-lock.json              # Lock file for dependencies
├── README.md                      # Docusaurus project README
├── sidebars.ts                    # Sidebar configuration (TypeScript)
└── tsconfig.json                  # TypeScript configuration
```

## Key Organizational Changes

1. **Single src Directory**: Contains both frontend and backend source code in a clean structure
2. **Frontend**: Docusaurus-based textbook with all necessary configuration
3. **Backend**: FastAPI implementation with all required routes and services
4. **Proper Separation**: Clear distinction between frontend and backend components

## Module Descriptions

### 1. Textbook Module (`modules/textbook/claude.md`)
- Handles Docusaurus-based textbook platform
- Manages chapter content and user interface components
- Implements personalization features
- Supports multilingual content (English/Urdu)

### 2. Content Generation Module (`modules/content-generation/claude.md`)
- Implements Claude Code Subagents for content generation
- Provides Claude Code Skills for specific tasks
- Manages content review and quality assurance
- Handles automated content generation workflows

### 3. AI Integration Module (`modules/ai-integration/claude.md`)
- Manages RAG (Retrieval Augmented Generation) system
- Handles chatbot integration with OpenAI ChatKit/Agents SDK
- Processes vector database operations with Qdrant Cloud
- Provides AI-powered translation services

## Frontend Structure (Docusaurus)

### Key Files:
- `docusaurus.config.js`: Main Docusaurus configuration with site metadata and settings
- `sidebars.js`: Navigation structure for textbook chapters
- `docs/intro.md`: Sample introduction document
- `src/css/custom.css`: Custom styling for textbook features

### Features Implemented:
- Personalization button styling
- Urdu translation button styling
- Chatbot sidebar styling
- Responsive design

## Backend Structure (FastAPI)

### Key Files:
- `main.py`: Main FastAPI application with CORS and route inclusion
- `requirements.txt`: Dependencies including FastAPI, Qdrant, OpenAI, Neon Postgres
- `routes/rag.py`: RAG system endpoints (/embed, /query, /query-selected, /log-question)
- `routes/auth.py`: Authentication endpoints (/register, /login, /profile)
- `routes/translation.py`: Translation endpoints (/translate, /toggle-language)

### API Endpoints Implemented:
1. **RAG System**:
   - POST `/api/v1/embed` - Embed textbook content into vector database
   - POST `/api/v1/query` - Query entire textbook content
   - POST `/api/v1/query-selected` - Query selected text only
   - POST `/api/v1/log-question` - Log questions for analytics

2. **Authentication**:
   - POST `/api/v1/register` - User registration with background questions
   - POST `/api/v1/login` - User authentication
   - GET `/api/v1/profile/{user_id}` - Get user profile

3. **Translation**:
   - POST `/api/v1/translate` - Translate between English and Urdu
   - POST `/api/v1/toggle-language` - Toggle content language preference

## Environment Configuration

### `.env` File Contains:
- OpenAI API key configuration
- Qdrant Cloud URL and API key
- Neon Postgres database URL
- Better Auth configuration
- Application port and URL settings

## Package Management

### Root `package.json` Includes:
- Scripts for running frontend and backend together
- Concurrent execution of both services
- Installation scripts for both frontend and backend

## Next Steps

The project structure is now properly organized with a single src directory containing both frontend and backend as requested. You can:

1. Install frontend dependencies: `cd Book/src/frontend/docusaurus && npm install`
2. Install backend dependencies: `cd Book/src/backend && pip install -r requirements.txt`
3. Set up environment variables in the `.env` file
4. Begin implementing the specific features outlined in the specs/
5. Run the application with appropriate commands for both frontend and backend

This structure follows the requirements specified in your original project description, with a clean organization that separates frontend and backend while keeping them in a single src directory, three specialized modules, and all necessary configuration files to begin development.