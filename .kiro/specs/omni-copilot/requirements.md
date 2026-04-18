# Requirements Document

## Introduction

Omni Copilot is a full-stack agentic AI web application that enables users to search and interact with multiple productivity tools (Google Drive, Gmail, Google Calendar, Notion, Slack) from a unified chat interface. The system uses LangGraph orchestration with Llama 3 via Groq to autonomously decide which tools to query, execute searches in parallel, and synthesize results with source attribution. The application features real OAuth integrations, streaming responses, and semantic search capabilities via Pinecone embeddings.

## Glossary

- **Omni Copilot System**: The complete web application including frontend, backend, and AI agent
- **Agent**: The LangGraph-orchestrated AI system that routes queries, executes tools, and synthesizes responses
- **Router Node**: LangGraph node that analyzes user queries and selects relevant tools
- **Tool Executor Node**: LangGraph node that runs selected tools in parallel using asyncio
- **Synthesizer Node**: LangGraph node that combines tool results and streams the final answer
- **Source Card**: UI component displaying a search result with tool icon, title, subtitle, and status badge
- **Integration**: A connected third-party service (Drive, Gmail, Calendar, Notion, Slack)
- **Tool**: A LangChain BaseTool implementation that calls a specific third-party API
- **OAuth Token**: Access and refresh tokens stored per user per integration
- **SSE**: Server-Sent Events protocol for streaming responses from backend to frontend
- **Frontend**: Vite + React + TypeScript application with CSS modules
- **Backend**: Python FastAPI application with LangGraph agent
- **Pinecone**: Vector database for semantic search over user documents
- **Groq**: Fast inference API provider for Llama 3 models

## Requirements

### Requirement 1

**User Story:** As a user, I want to authenticate with my Google account, so that I can securely access the Omni Copilot system.

#### Acceptance Criteria

1. WHEN a user visits the login page THEN the Omni Copilot System SHALL display a Google OAuth sign-in button
2. WHEN a user clicks the Google OAuth sign-in button THEN the Omni Copilot System SHALL initiate the Google OAuth flow
3. WHEN Google OAuth completes successfully THEN the Omni Copilot System SHALL create a user session with a JWT token
4. WHEN a user session is created THEN the Omni Copilot System SHALL store the user record in the database with email, name, and creation timestamp
5. WHEN a JWT token is issued THEN the Omni Copilot System SHALL include the token in subsequent API requests for authentication

### Requirement 2

**User Story:** As a user, I want to connect my productivity tools during onboarding, so that the agent can search across my data sources.

#### Acceptance Criteria

1. WHEN a user completes authentication THEN the Omni Copilot System SHALL redirect the user to the onboarding page
2. WHEN the onboarding page loads THEN the Omni Copilot System SHALL display integration cards for Google Drive, Gmail, Google Calendar, Notion, and Slack
3. WHEN a user clicks a connect button for an integration THEN the Omni Copilot System SHALL initiate the OAuth flow for that provider
4. WHEN an OAuth flow completes successfully THEN the Omni Copilot System SHALL store the access token, refresh token, scope, and expiration in the integrations table
5. WHEN a user clicks skip on an integration THEN the Omni Copilot System SHALL allow progression without connecting that integration
6. WHEN a user attempts to proceed to the workspace THEN the Omni Copilot System SHALL require at least one connected integration
7. WHEN at least one integration is connected and the user proceeds THEN the Omni Copilot System SHALL redirect to the workspace page

### Requirement 3

**User Story:** As a user, I want to ask questions in natural language, so that the agent can search my connected tools and provide synthesized answers.

#### Acceptance Criteria

1. WHEN a user types a message in the workspace chat input THEN the Omni Copilot System SHALL send the message to the backend via POST /api/chat
2. WHEN the backend receives a chat message THEN the Agent SHALL pass the message to the Router Node
3. WHEN the Router Node processes a message THEN the Agent SHALL analyze the query and select relevant tools from the available integrations
4. WHEN tools are selected THEN the Tool Executor Node SHALL execute the selected tools in parallel using asyncio
5. WHEN all tools complete execution THEN the Synthesizer Node SHALL combine results and generate a response using Llama 3 via Groq
6. WHEN the Synthesizer Node generates a response THEN the Backend SHALL stream the response token by token to the Frontend via Server-Sent Events
7. WHEN the Frontend receives SSE tokens THEN the Omni Copilot System SHALL render tokens incrementally in the chat interface

### Requirement 4

**User Story:** As a user, I want to see which tools were searched and what results were found, so that I can verify the sources of information.

#### Acceptance Criteria

1. WHEN the Agent completes a search across tools THEN the Omni Copilot System SHALL include source metadata with each result
2. WHEN source metadata is available THEN the Frontend SHALL display source cards in a grid layout
3. WHEN displaying a source card THEN the Omni Copilot System SHALL show the tool icon, result title, subtitle, and status badge
4. WHEN multiple sources are returned THEN the Omni Copilot System SHALL organize source cards in a 2x2 grid layout
5. WHEN a source card is displayed THEN the Omni Copilot System SHALL indicate which integration the result originated from

### Requirement 5

**User Story:** As a user, I want to search my Google Drive files, so that I can find documents and content stored in Drive.

#### Acceptance Criteria

1. WHEN the DriveSearchTool is invoked THEN the Tool SHALL call the Google Drive API using the user's stored OAuth token
2. WHEN searching Drive THEN the DriveSearchTool SHALL query files and documents matching the search criteria
3. WHEN Drive results are found THEN the DriveSearchTool SHALL return file names, content snippets, and metadata
4. WHEN the OAuth token is expired THEN the DriveSearchTool SHALL refresh the token using the stored refresh token
5. WHEN the Drive API returns results THEN the DriveSearchTool SHALL format results for the Synthesizer Node

### Requirement 6

**User Story:** As a user, I want to search my Gmail threads, so that I can find relevant email conversations.

#### Acceptance Criteria

1. WHEN the GmailSearchTool is invoked THEN the Tool SHALL call the Gmail API using the user's stored OAuth token
2. WHEN searching Gmail THEN the GmailSearchTool SHALL query email threads matching the search criteria
3. WHEN Gmail results are found THEN the GmailSearchTool SHALL return thread subjects, sender information, and message content
4. WHEN the OAuth token is expired THEN the GmailSearchTool SHALL refresh the token using the stored refresh token
5. WHEN the Gmail API returns results THEN the GmailSearchTool SHALL format results for the Synthesizer Node

### Requirement 7

**User Story:** As a user, I want to search my Google Calendar events, so that I can find meetings and scheduled activities.

#### Acceptance Criteria

1. WHEN the CalendarFetchTool is invoked THEN the Tool SHALL call the Google Calendar API using the user's stored OAuth token
2. WHEN fetching calendar events THEN the CalendarFetchTool SHALL query events matching the time range or search criteria
3. WHEN calendar results are found THEN the CalendarFetchTool SHALL return event titles, times, attendees, and descriptions
4. WHEN the OAuth token is expired THEN the CalendarFetchTool SHALL refresh the token using the stored refresh token
5. WHEN the Calendar API returns results THEN the CalendarFetchTool SHALL format results for the Synthesizer Node

### Requirement 8

**User Story:** As a user, I want to search my Notion pages, so that I can find notes and documentation stored in Notion.

#### Acceptance Criteria

1. WHEN the NotionSearchTool is invoked THEN the Tool SHALL call the Notion API using the user's stored OAuth token
2. WHEN searching Notion THEN the NotionSearchTool SHALL query pages and databases matching the search criteria
3. WHEN Notion results are found THEN the NotionSearchTool SHALL return page titles, content blocks, and metadata
4. WHEN the OAuth token is expired THEN the NotionSearchTool SHALL refresh the token using the stored refresh token
5. WHEN the Notion API returns results THEN the NotionSearchTool SHALL format results for the Synthesizer Node

### Requirement 9

**User Story:** As a user, I want to search my Slack messages, so that I can find team discussions and shared information.

#### Acceptance Criteria

1. WHEN the SlackSearchTool is invoked THEN the Tool SHALL call the Slack Web API using the user's stored OAuth token
2. WHEN searching Slack THEN the SlackSearchTool SHALL query messages matching the search criteria
3. WHEN Slack results are found THEN the SlackSearchTool SHALL return message content, channel names, sender information, and timestamps
4. WHEN the OAuth token is expired THEN the SlackSearchTool SHALL refresh the token using the stored refresh token
5. WHEN the Slack API returns results THEN the SlackSearchTool SHALL format results for the Synthesizer Node

### Requirement 10

**User Story:** As a user, I want semantic search over my documents, so that I can find relevant content even when exact keywords don't match.

#### Acceptance Criteria

1. WHEN documents are retrieved from Drive or Notion THEN the Omni Copilot System SHALL generate embeddings using OpenAI text-embedding-3-small
2. WHEN embeddings are generated THEN the Omni Copilot System SHALL store vectors in Pinecone with document metadata
3. WHEN a user query requires semantic search THEN the Agent SHALL query Pinecone for similar documents
4. WHEN Pinecone returns similar documents THEN the Agent SHALL include these results in the tool execution results
5. WHEN semantic search results are available THEN the Synthesizer Node SHALL incorporate them into the final response

### Requirement 11

**User Story:** As a user, I want to filter search results by specific tools, so that I can narrow results to a particular integration.

#### Acceptance Criteria

1. WHEN the workspace chat interface loads THEN the Omni Copilot System SHALL display filter pills for All, Docs, Mail, and Calendar
2. WHEN a user clicks a filter pill THEN the Frontend SHALL highlight the selected filter
3. WHEN a filter is active THEN the Frontend SHALL send the filter preference with the chat message
4. WHEN the Router Node receives a filter preference THEN the Agent SHALL restrict tool selection to the specified integration
5. WHEN filtered results are returned THEN the Frontend SHALL display only source cards matching the active filter

### Requirement 12

**User Story:** As a user, I want to see my connected integrations and their status, so that I can verify which tools are available for search.

#### Acceptance Criteria

1. WHEN the workspace page loads THEN the Omni Copilot System SHALL fetch connected integrations via GET /api/integrations
2. WHEN integrations are fetched THEN the Frontend SHALL display each integration in the sidebar panel
3. WHEN an integration is connected THEN the Omni Copilot System SHALL display a green status indicator
4. WHEN an integration is not connected THEN the Omni Copilot System SHALL display a grey status indicator
5. WHEN integration status changes THEN the Frontend SHALL update the status indicator in real-time

### Requirement 13

**User Story:** As a user, I want to see conversation history, so that I can review past interactions with the agent.

#### Acceptance Criteria

1. WHEN a user sends a message THEN the Omni Copilot System SHALL store the message in the messages table with role, content, and sources
2. WHEN the agent responds THEN the Omni Copilot System SHALL store the response in the messages table
3. WHEN a user opens a conversation THEN the Omni Copilot System SHALL fetch message history via GET /api/conversations/:id/messages
4. WHEN message history is fetched THEN the Frontend SHALL display messages in chronological order
5. WHEN a new conversation is created THEN the Omni Copilot System SHALL create a conversation record via POST /api/conversations

### Requirement 14

**User Story:** As a user, I want to see a typing indicator while the agent is processing, so that I know the system is working on my request.

#### Acceptance Criteria

1. WHEN a user sends a message THEN the Frontend SHALL display an animated typing indicator
2. WHEN the SSE stream begins THEN the Frontend SHALL continue displaying the typing indicator
3. WHEN the first token arrives THEN the Frontend SHALL hide the typing indicator and begin rendering response tokens
4. WHEN the stream completes THEN the Frontend SHALL display the complete response with source cards
5. WHEN an error occurs THEN the Frontend SHALL hide the typing indicator and display an error message

### Requirement 15

**User Story:** As a user, I want to see quick suggestion chips after the welcome message, so that I know what kinds of questions I can ask.

#### Acceptance Criteria

1. WHEN a new conversation starts THEN the Omni Copilot System SHALL display a welcome message
2. WHEN the welcome message is displayed THEN the Frontend SHALL show suggestion chips below the message
3. WHEN suggestion chips are displayed THEN the Omni Copilot System SHALL include examples like "Today's schedule", "Unread emails", and "Slack this week"
4. WHEN a user clicks a suggestion chip THEN the Frontend SHALL populate the input field with the suggestion text
5. WHEN a suggestion is selected THEN the Frontend SHALL submit the message automatically

### Requirement 16

**User Story:** As a visitor, I want to learn about Omni Copilot features on the landing page, so that I can decide whether to sign up.

#### Acceptance Criteria

1. WHEN a visitor loads the landing page THEN the Omni Copilot System SHALL display a hero section with the value proposition
2. WHEN the landing page loads THEN the Omni Copilot System SHALL display an integrations strip showing supported services
3. WHEN the landing page loads THEN the Omni Copilot System SHALL display a features grid highlighting universal search, smart summaries, task extraction, context linking, and privacy
4. WHEN the landing page loads THEN the Omni Copilot System SHALL display a "how it works" section with step-by-step explanation
5. WHEN the landing page loads THEN the Omni Copilot System SHALL display a final call-to-action section with a "Get Started" button
6. WHEN a visitor clicks "Get Started" THEN the Omni Copilot System SHALL redirect to the login page

### Requirement 17

**User Story:** As a developer, I want all API requests to be authenticated, so that user data remains secure.

#### Acceptance Criteria

1. WHEN the Frontend makes an API request THEN the Omni Copilot System SHALL include the JWT token in the Authorization header
2. WHEN the Backend receives an API request THEN the Omni Copilot System SHALL validate the JWT token
3. WHEN the JWT token is invalid or missing THEN the Backend SHALL return a 401 Unauthorized response
4. WHEN the JWT token is valid THEN the Backend SHALL extract the user ID and process the request
5. WHEN a user's OAuth token expires THEN the Backend SHALL refresh the token automatically using the stored refresh token

### Requirement 18

**User Story:** As a developer, I want the agent to use Llama 3 via Groq for fast inference, so that responses are generated quickly.

#### Acceptance Criteria

1. WHEN the Synthesizer Node generates a response THEN the Agent SHALL use the ChatGroq class from langchain_groq
2. WHEN calling ChatGroq THEN the Agent SHALL specify the model llama3-3b-8192
3. WHEN calling ChatGroq THEN the Agent SHALL enable streaming mode
4. WHEN Groq returns tokens THEN the Backend SHALL stream tokens to the Frontend via SSE
5. WHEN embeddings are needed THEN the Omni Copilot System SHALL use OpenAI text-embedding-3-small exclusively for Pinecone vectors

### Requirement 19

**User Story:** As a developer, I want the database schema to support users, integrations, conversations, and messages, so that all application data is persisted correctly.

#### Acceptance Criteria

1. WHEN the Backend initializes THEN the Omni Copilot System SHALL create a users table with id, email, name, and created_at columns
2. WHEN the Backend initializes THEN the Omni Copilot System SHALL create an integrations table with id, user_id, provider, access_token, refresh_token, scope, and expires_at columns
3. WHEN the Backend initializes THEN the Omni Copilot System SHALL create a conversations table with id, user_id, title, and created_at columns
4. WHEN the Backend initializes THEN the Omni Copilot System SHALL create a messages table with id, conversation_id, role, content, sources as JSON, and created_at columns
5. WHEN a user is created THEN the Omni Copilot System SHALL store the user record in the users table using SQLAlchemy

### Requirement 20

**User Story:** As a developer, I want the frontend to use plain CSS modules with a dark theme, so that the UI matches the premium design aesthetic.

#### Acceptance Criteria

1. WHEN the Frontend renders any page THEN the Omni Copilot System SHALL use CSS modules for styling
2. WHEN CSS variables are defined THEN the Frontend SHALL use #080810 for the background color
3. WHEN CSS variables are defined THEN the Frontend SHALL use #111118 for surface colors
4. WHEN CSS variables are defined THEN the Frontend SHALL use a purple-to-teal gradient for accent colors
5. WHEN CSS variables are defined THEN the Frontend SHALL use white text with varying opacity levels
