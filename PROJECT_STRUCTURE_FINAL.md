# Physical AI & Humanoid Robotics Textbook - Final Project Structure

## Overview
This document outlines the final project structure for the Physical AI & Humanoid Robotics Textbook project with src properly organized inside the Book directory.

## Complete Directory Structure

```
physical-ai-textbook/
├── .env                           # Environment variables
├── .gitignore                     # Git ignore rules
├── README.md                      # Project documentation
├── package.json                   # Root package configuration
├── CLAUDE.md                      # Claude Code rules (from original project)
├── PROJECT_STRUCTURE.md           # Previous structure documentation
├── PROJECT_STRUCTURE_FINAL.md     # This file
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
│   ├── node_modules/              # Node.js dependencies
│   ├── static/                    # Static files
│   ├── docusaurus.config.ts       # Docusaurus config (TypeScript)
│   ├── package.json               # Docusaurus project config
│   ├── package-lock.json          # Lock file for dependencies
│   ├── README.md                  # Docusaurus project README
│   ├── sidebars.ts                # Sidebar configuration (TypeScript)
│   └── tsconfig.json              # TypeScript configuration
└── .specify/                      # Spec-Kit Plus configuration
    └── memory/
        └── constitution.md        # Project constitution
```

## Key Organizational Changes

1. **Book Directory**: Contains the main textbook application with proper Docusaurus setup
2. **Book/src Directory**: Contains both frontend and backend source code
3. **Frontend**: Docusaurus-based textbook with all necessary configuration
4. **Backend**: FastAPI implementation with all required routes and services

## Module Descriptions

1. Module 1: The Robotic Nervous System (ROS 2)
Focus: Middleware for robot control.
ROS 2 Nodes, Topics, and Services.
Bridging Python Agents to ROS controllers using rclpy.
Understanding URDF (Unified Robot Description Format) for humanoids.


2. Module 2: The Digital Twin (Gazebo & Unity)
Focus: Physics simulation and environment building.
Simulating physics, gravity, and collisions in Gazebo.
High-fidelity rendering and human-robot interaction in Unity.
Simulating sensors: LiDAR, Depth Cameras, and IMUs.


3. Module 3: The AI-Robot Brain (NVIDIA Isaac™)
Focus: Advanced perception and training.
NVIDIA Isaac Sim: Photorealistic simulation and synthetic data generation.
Isaac ROS: Hardware-accelerated VSLAM (Visual SLAM) and navigation.
Nav2: Path planning for bipedal humanoid movement.


4. Module 4: Vision-Language-Action (VLA)
Focus: The convergence of LLMs and Robotics.	
Voice-to-Action: Using OpenAI Whisper for voice commands.
Cognitive Planning: Using LLMs to translate natural language ("Clean the room") into a sequence of ROS 2 actions.
Capstone Project: The Autonomous Humanoid. A final project where a simulated robot receives a voice command, plans a path, navigates obstacles, identifies an object using computer vision, and manipulates it.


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

<!-- ### API Endpoints Implemented:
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

The project structure is now properly organized with src inside the Book directory as requested. You can:

1. Install frontend dependencies: `cd Book && npm install`
2. Install backend dependencies: `cd Book/src/backend && pip install -r requirements.txt`
3. Set up environment variables in the `.env` file
4. Begin implementing the specific features outlined in the specs/
5. Run the application with appropriate commands for both frontend and backend

This structure follows the requirements specified in your original project description, with src properly placed inside the Book directory, three specialized modules, and all necessary configuration files to begin development. -->