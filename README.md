# Physical AI & Humanoid Robotics Textbook

A comprehensive textbook for teaching Physical AI and Humanoid Robotics with integrated AI-powered features.

## Project Structure

```
physical-ai-textbook/
├── Book/
│   ├── src/
│   │   ├── frontend/
│   │   │   └── docusaurus/
│   │   └── backend/
│   │       └── api/
├── modules/
│   ├── textbook/
│   ├── content-generation/
│   └── ai-integration/
├── specs/
└── history/
```

## Modules

### 1. Textbook Module
- Docusaurus-based textbook platform
- Chapter content management
- User interface components
- Personalization features
- Urdu translation capabilities

### 2. Content Generation Module
- Claude Code Subagents for content generation
- Claude Code Skills for specific tasks
- Content review and quality assurance
- Automated content generation workflows

### 3. AI Integration Module
- RAG (Retrieval Augmented Generation) system
- Chatbot integration with OpenAI ChatKit/Agents SDK
- Vector database operations with Qdrant Cloud
- AI-powered translation services

## Features

- Interactive textbook with Docusaurus
- AI-powered RAG chatbot for answering questions
- User authentication with better-auth
- Content personalization based on user profile
- English ↔ Urdu translation
- Claude Code Subagents and Skills
- Deployment to GitHub Pages

## Setup

### Frontend (Docusaurus)
```bash
cd Book
npm install
npm start
```

### Backend (FastAPI)
```bash
cd Book/src/backend
pip install -r requirements.txt
uvicorn api.main:app --reload
```

## Technologies Used

- **Frontend**: Docusaurus 3.9
- **Backend**: FastAPI
- **Database**: Neon Serverless Postgres
- **Vector Store**: Qdrant Cloud
- **AI**: OpenAI ChatKit/Agents SDK
- **Authentication**: better-auth
- **AI Framework**: Claude Code Subagents and Skills