# Textbook for Teaching Physical AI & Humanoid Robotics Course - Specification

## 1. Project Overview

### 1.1 Title
Create a Textbook for Teaching Physical AI & Humanoid Robotics Course

### 1.2 Objective
Develop a comprehensive, interactive textbook that teaches Physical AI and Humanoid Robotics using modern web technologies, with integrated AI-powered features for enhanced learning.

### 1.3 Scope
This project encompasses a complete textbook platform with:
- Interactive content delivered through Docusaurus
- AI-powered RAG chatbot for answering questions
- User authentication and personalization features
- Multilingual support (English/Urdu)
- Advanced AI features using Claude Code Subagents and Skills

## 2. Functional Requirements

### 2.1 Textbook Platform (Docusaurus)
**Framework**: Docusaurus 3.9
**Deployment**: GitHub Pages

#### 2.1.1 Content Structure
- Preface
- Introduction to Physical AI
- Robotics Foundations
- Sensors & Actuators
- Control Systems & Kinematics
- AI for Humanoid Locomotion
- Reinforcement Learning for Robotics
- Embodied Intelligence
- Designing Humanoid Robots
- Safety, Ethics & Future Trends
- Personalized Learning Add-on
- Glossary
- Summary

#### 2.1.2 User Interface Features
- Personalized mode button
- Urdu translation button
- Embedded chatbot sidebar or widget

### 2.2 RAG Chatbot System
**Backend**: FastAPI
**Vector Store**: Qdrant Cloud (Free Tier)
**Database**: Neon Serverless Postgres
**LLM**: OpenAI ChatKit / Agents SDK

#### 2.2.1 Core Abilities
- Answer questions from full book content
- Answer using only highlighted user text
- Log user questions to Neon for improvement analytics

### 2.3 Authentication System (Bonus 50 points)
**Library**: better-auth

#### 2.3.1 User Registration
- Signup functionality
- Signin functionality
- During signup, collect user's hardware and software background

#### 2.3.2 User Profile Management
- Store user background responses in Neon Postgres
- Enable personalized chapter content based on user profile

### 2.4 User Personalization in Chapters (Bonus 50 points)
#### 2.4.1 Personalization Features
- "Personalize Content" button for logged-in users
- Dynamic content updates based on:
  - Novice level
  - Intermediate level
  - Advanced user level
  - Hardware familiarity
  - Coding background

### 2.5 Urdu Translation System (Bonus 50 points)
#### 2.5.1 Translation Features
- "Translate to Urdu" button for each chapter
- Real-time translation using ChatKit/Agents SDK
- Toggle between English ↔ Urdu

### 2.6 Subagents System (up to 50 bonus points)
#### 2.6.1 Required Subagents
- Content Generator Subagent
- Technical Reviewer Subagent

### 2.7 Skills System (up to 50 bonus points)
#### 2.7.1 Required Skills
- Chapter Generation Skill
- Glossary Builder Skill

## 3. Non-Functional Requirements

### 3.1 Performance
- Page load time under 3 seconds
- RAG chatbot response time under 5 seconds
- Smooth UI interactions with <100ms response time

### 3.2 Security
- Secure authentication using better-auth
- Protected API endpoints
- Safe handling of user data
- Secure integration with external APIs

### 3.3 Scalability
- Support for concurrent users
- Efficient vector search performance
- Database connection pooling

### 3.4 Accessibility
- WCAG 2.1 AA compliance
- Screen reader compatibility
- Keyboard navigation support
- Multilingual support (English/Urdu)

### 3.5 Reliability
- 99.9% uptime for production deployment
- Error handling and graceful degradation
- Data backup and recovery procedures

## 4. Technical Architecture

### 4.1 Frontend
- Docusaurus 3.9 for static site generation
- React-based components for interactive features
- Responsive design for all device sizes

### 4.2 Backend
- FastAPI for REST API endpoints
- OpenAI ChatKit/Agents SDK for AI interactions
- Better-auth for authentication

### 4.3 Data Storage
- Neon Serverless Postgres for user data and analytics
- Qdrant Cloud for vector storage and retrieval
- GitHub Pages for static content hosting

### 4.4 AI/ML Components
- OpenAI models for content generation and translation
- Embedding models for RAG system
- Claude Code for subagents and skills

## 5. Integration Points

### 5.1 External Services
- OpenAI API for LLM capabilities
- Qdrant Cloud for vector database
- Neon Postgres for relational database
- GitHub Pages for hosting

### 5.2 Internal Components
- Authentication system connected to personalization
- RAG chatbot connected to textbook content
- Translation system integrated with all chapters
- Analytics logging system

## 6. Acceptance Criteria

### 6.1 Core Features
- [ ] Complete textbook with all specified chapters
- [ ] Functional RAG chatbot answering questions from book content
- [ ] Working authentication system with user profiles
- [ ] Deployed to GitHub Pages

### 6.2 Bonus Features
- [ ] Personalized content based on user background
- [ ] Urdu translation functionality
- [ ] Claude Code Subagents implementation
- [ ] Claude Code Skills implementation

### 6.3 Quality Requirements
- [ ] All pages load within performance requirements
- [ ] All features accessible to users with disabilities
- [ ] Secure handling of user authentication
- [ ] Proper error handling and user feedback

## 7. Constraints and Assumptions

### 7.1 Constraints
- Must use specified technology stack (Docusaurus, FastAPI, Qdrant, Neon, OpenAI)
- Free tier limitations for Qdrant Cloud and Neon Postgres
- GitHub Pages hosting restrictions

### 7.2 Assumptions
- Users have internet access for AI features
- OpenAI API access is available
- Users have modern browsers supporting required features

## 8. Success Metrics

### 8.1 User Experience
- User engagement time on pages
- User satisfaction with personalized content
- Usage of chatbot and translation features

### 8.2 Technical Performance
- Page load times
- API response times
- Error rates and system availability

### 8.3 Educational Effectiveness
- User completion rates of chapters
- Feedback on content quality and clarity
- Effectiveness of personalized learning