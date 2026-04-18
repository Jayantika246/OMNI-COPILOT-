# Design Document

## Overview

Omni Copilot is a full-stack agentic AI application that provides unified search and interaction across multiple productivity tools through a conversational interface. The system consists of a React frontend built with Vite and TypeScript, a Python FastAPI backend with LangGraph orchestration, and real OAuth integrations with Google Drive, Gmail, Google Calendar, Notion, and Slack. The agent uses Llama 3 via Groq for fast inference and streams responses in real-time via Server-Sent Events. Semantic search is powered by Pinecone vector embeddings generated using OpenAI's text-embedding-3-small model.

## Architecture

### System Architecture

The application follows a three-tier architecture:

1. **Frontend Layer** (Vite + React + TypeScript)
   - Single-page application with React Router for navigation
   - Zustand for global state management
   - Plain CSS modules for styling with dark theme
   - SSE client for streaming responses
   - OAuth redirect handling

2. **Backend Layer** (Python + FastAPI)
   - RESTful API endpoints for authentication, integrations, and chat
   - JWT-based authentication middleware
   - SQLAlchemy ORM with SQLite database
   - OAuth token management and refresh logic
   - SSE streaming endpoint for agent responses

3. **Agent Layer** (LangGraph + LangChain)
   - LangGraph state machine with three nodes:
     - **Router Node**: Analyzes queries and selects relevant tools
     - **Tool Executor Node**: Runs tools in parallel via asyncio
     - **Synthesizer Node**: Combines results and streams responses
   - LangChain BaseTool implementations for each integration
   - ChatGroq for LLM inference (llama3-70b-8192)
   - Pinecone for semantic vector search

### Data Flow

1. User submits query in workspace chat
2. Frontend sends POST /api/chat with message and JWT token
3. Backend validates JWT and extracts user_id
4. Backend passes message to LangGraph agent
5. Router Node analyzes query and selects tools (e.g., GmailSearchTool, DriveSearchTool)
6. Tool Executor Node runs selected tools in parallel using asyncio
7. Each tool fetches OAuth token from database and calls third-party API
8. Tool results are collected and passed to Synthesizer Node
9. Synthesizer Node calls ChatGroq with streaming enabled
10. Backend streams tokens via SSE to frontend
11. Frontend renders tokens incrementally and displays source cards when complete

### Technology Stack

**Frontend:**
- Vite 5.x
- React 18.x
- TypeScript 5.x
- React Router 6.x
- Zustand 4.x
- CSS Modules

**Backend:**
- Python 3.11+
- FastAPI 0.110+
- SQLAlchemy 2.x
- SQLite
- Pydantic for validation
- python-jose for JWT
- httpx for async HTTP requests

**Agent:**
- LangGraph 0.2+
- LangChain 0.2+
- langchain-groq
- Groq API (llama3-3b-8192)
- OpenAI API (text-embedding-3-small for embeddings only)
- Pinecone vector database

**Integrations:**
- Google OAuth 2.0 (Drive, Gmail, Calendar)
- Notion OAuth 2.0
- Slack OAuth 2.0

## Components and Interfaces

### Frontend Components

#### Pages

**LandingPage**
- Navbar with logo and "Get Started" CTA
- Hero section with headline and subheadline
- Integrations strip showing supported services
- App preview mockup
- Features grid (6 feature cards)
- How it works section (3 steps)
- Final CTA section
- Footer

**LoginPage**
- Centered card on dark background
- Google OAuth sign-in button
- Redirects to onboarding after successful auth

**OnboardingPage**
- Step-by-step integration connector
- Integration cards for Google, Notion, Slack
- Connect button per integration (triggers OAuth)
- Skip button per integration
- Continue button (enabled when at least one integration connected)
- Redirects to workspace when complete

**WorkspacePage**
- IconRailSidebar (Chat, Search, Tasks, Integrations icons)
- IntegrationsPanelSidebar (list of connected integrations with status dots)
- ChatArea (main conversation interface)
- FilterPills (All, Docs, Mail, Calendar)
- MessageBubble components (user and assistant)
- SourceCardGrid (2x2 grid of source cards)
- SuggestionChips (quick action buttons)
- TypingIndicator (animated dots)
- ChatInput (textarea with attach button and gradient send button)

#### Shared Components

**Button**
- Variants: primary (gradient), secondary (outline), ghost
- Props: onClick, disabled, loading, children

**SourceCard**
- Props: tool (drive | gmail | calendar | notion | slack), title, subtitle, status, onClick
- Displays tool icon, title, subtitle, status badge

**IntegrationCard**
- Props: provider, connected, onConnect, onSkip
- Shows provider logo, connection status, connect/skip buttons

**FilterPill**
- Props: label, active, onClick
- Pill-shaped button with active state styling

#### State Management (Zustand)

**authStore**
- user: User | null
- token: string | null
- login(token, user)
- logout()

**integrationsStore**
- integrations: Integration[]
- fetchIntegrations()
- connectIntegration(provider)

**chatStore**
- conversations: Conversation[]
- currentConversation: Conversation | null
- messages: Message[]
- sendMessage(content, filter?)
- streamResponse(conversationId)

### Backend Components

#### API Endpoints

**Authentication**
- POST /api/auth/google - Initiates Google OAuth flow
- GET /api/auth/google/callback - Handles OAuth callback, creates user, returns JWT

**Integrations**
- GET /api/integrations - Returns connected integrations for authenticated user
- POST /api/integrations/connect/:provider - Initiates OAuth flow for provider
- GET /api/integrations/callback/:provider - Handles OAuth callback, stores tokens

**Chat**
- POST /api/chat - Accepts message, runs agent, streams response via SSE
  - Request: { message: string, conversationId?: string, filter?: string }
  - Response: SSE stream with tokens and source metadata

**Conversations**
- GET /api/conversations - List recent conversations for user
- POST /api/conversations - Create new conversation
- GET /api/conversations/:id/messages - Fetch message history

#### Database Models (SQLAlchemy)

**User**
```python
id: int (primary key)
email: str (unique, indexed)
name: str
created_at: datetime
```

**Integration**
```python
id: int (primary key)
user_id: int (foreign key to User)
provider: str (drive | gmail | calendar | notion | slack)
access_token: str (encrypted)
refresh_token: str (encrypted)
scope: str
expires_at: datetime
```

**Conversation**
```python
id: int (primary key)
user_id: int (foreign key to User)
title: str
created_at: datetime
```

**Message**
```python
id: int (primary key)
conversation_id: int (foreign key to Conversation)
role: str (user | assistant)
content: str
sources: JSON (list of source objects)
created_at: datetime
```

#### Services

**AuthService**
- validate_jwt(token: str) -> User
- create_jwt(user_id: int) -> str
- initiate_oauth(provider: str) -> str (OAuth URL)
- handle_oauth_callback(provider: str, code: str) -> User

**IntegrationService**
- get_user_integrations(user_id: int) -> List[Integration]
- store_oauth_tokens(user_id: int, provider: str, tokens: dict)
- refresh_token(integration: Integration) -> str (new access token)
- revoke_integration(integration_id: int)

**ChatService**
- create_conversation(user_id: int, title: str) -> Conversation
- get_conversation_messages(conversation_id: int) -> List[Message]
- store_message(conversation_id: int, role: str, content: str, sources: list)

### Agent Components

#### LangGraph State Machine

**AgentState** (TypedDict)
```python
{
  "query": str,
  "user_id": int,
  "filter": Optional[str],
  "selected_tools": List[str],
  "tool_results": Dict[str, Any],
  "final_response": str,
  "sources": List[Dict]
}
```

**Nodes:**

1. **router_node(state: AgentState) -> AgentState**
   - Analyzes query using Llama 3
   - Determines which tools are relevant
   - Updates state.selected_tools
   - Respects filter if provided

2. **tool_executor_node(state: AgentState) -> AgentState**
   - Fetches user integrations from database
   - Runs selected tools in parallel using asyncio.gather()
   - Each tool uses stored OAuth token
   - Updates state.tool_results with results from each tool

3. **synthesizer_node(state: AgentState) -> AgentState**
   - Constructs prompt with query and tool results
   - Calls ChatGroq with streaming=True
   - Yields tokens as they arrive
   - Extracts source metadata from tool results
   - Updates state.final_response and state.sources

**Graph Structure:**
```
START -> router_node -> tool_executor_node -> synthesizer_node -> END
```

#### LangChain Tools

**DriveSearchTool** (BaseTool)
- name: "drive_search"
- description: "Search Google Drive for files and documents"
- _run(query: str, user_id: int) -> str
  - Fetches Drive OAuth token from database
  - Calls Google Drive API v3 files.list with q parameter
  - Returns formatted results with file names, snippets, metadata

**GmailSearchTool** (BaseTool)
- name: "gmail_search"
- description: "Search Gmail for email threads"
- _run(query: str, user_id: int) -> str
  - Fetches Gmail OAuth token from database
  - Calls Gmail API v1 messages.list with q parameter
  - Fetches message details for each result
  - Returns formatted results with subjects, senders, content

**CalendarFetchTool** (BaseTool)
- name: "calendar_fetch"
- description: "Fetch Google Calendar events"
- _run(query: str, user_id: int) -> str
  - Fetches Calendar OAuth token from database
  - Calls Google Calendar API v3 events.list
  - Returns formatted results with event titles, times, attendees

**NotionSearchTool** (BaseTool)
- name: "notion_search"
- description: "Search Notion pages and databases"
- _run(query: str, user_id: int) -> str
  - Fetches Notion OAuth token from database
  - Calls Notion API v1 search endpoint
  - Returns formatted results with page titles, content blocks

**SlackSearchTool** (BaseTool)
- name: "slack_search"
- description: "Search Slack messages"
- _run(query: str, user_id: int) -> str
  - Fetches Slack OAuth token from database
  - Calls Slack Web API search.messages
  - Returns formatted results with message content, channels, senders

#### Pinecone Integration

**EmbeddingService**
- generate_embedding(text: str) -> List[float]
  - Uses OpenAI text-embedding-3-small
  - Returns 1536-dimensional vector

- upsert_document(doc_id: str, text: str, metadata: dict)
  - Generates embedding for document text
  - Upserts to Pinecone index with metadata

- semantic_search(query: str, top_k: int = 5) -> List[Dict]
  - Generates embedding for query
  - Queries Pinecone for similar vectors
  - Returns documents with similarity scores

## Data Models

### Frontend Types

```typescript
interface User {
  id: number;
  email: string;
  name: string;
}

interface Integration {
  id: number;
  provider: 'drive' | 'gmail' | 'calendar' | 'notion' | 'slack';
  connected: boolean;
  scope: string;
}

interface Conversation {
  id: number;
  title: string;
  createdAt: string;
}

interface Message {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  sources?: Source[];
  createdAt: string;
}

interface Source {
  tool: 'drive' | 'gmail' | 'calendar' | 'notion' | 'slack';
  title: string;
  subtitle: string;
  status: string;
  url?: string;
}

interface ChatRequest {
  message: string;
  conversationId?: number;
  filter?: 'all' | 'docs' | 'mail' | 'calendar';
}
```

### Backend Models

```python
# SQLAlchemy models defined in Components section

# Pydantic schemas for API validation

class UserCreate(BaseModel):
    email: str
    name: str

class UserResponse(BaseModel):
    id: int
    email: str
    name: str

class IntegrationResponse(BaseModel):
    id: int
    provider: str
    connected: bool
    scope: str

class MessageCreate(BaseModel):
    message: str
    conversation_id: Optional[int]
    filter: Optional[str]

class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    sources: List[dict]
    created_at: datetime
```

## C
orrectness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Authentication Properties

**Property 1: JWT creation on successful OAuth**
*For any* successful Google OAuth completion, the system should create a valid JWT token containing the user's ID.
**Validates: Requirements 1.3**

**Property 2: User persistence completeness**
*For any* user creation, the stored user record should contain email, name, and created_at timestamp fields.
**Validates: Requirements 1.4**

**Property 3: JWT inclusion in authenticated requests**
*For any* API request from an authenticated session, the request should include the JWT token in the Authorization header.
**Validates: Requirements 1.5**

### Onboarding Properties

**Property 4: OAuth initiation for any provider**
*For any* supported integration provider (Google, Notion, Slack), clicking the connect button should initiate the OAuth flow for that specific provider.
**Validates: Requirements 2.3**

**Property 5: OAuth token persistence**
*For any* successful OAuth completion, the system should store access_token, refresh_token, scope, and expires_at in the integrations table.
**Validates: Requirements 2.4**

**Property 6: Skip allows progression**
*For any* integration, clicking skip should not block progression to the next integration or workspace.
**Validates: Requirements 2.5**

**Property 7: Minimum integration requirement**
*For any* onboarding state, proceeding to workspace should be blocked unless at least one integration is connected.
**Validates: Requirements 2.6**

**Property 8: Workspace redirect on valid completion**
*For any* onboarding state with at least one connected integration, proceeding should redirect to the workspace page.
**Validates: Requirements 2.7**

### Agent Orchestration Properties

**Property 9: Message routing to backend**
*For any* user message typed in the workspace chat, the system should send a POST request to /api/chat.
**Validates: Requirements 3.1**

**Property 10: Router receives all messages**
*For any* chat message received by the backend, the Agent should pass it to the Router Node.
**Validates: Requirements 3.2**

**Property 11: Router produces tool selections**
*For any* query processed by the Router Node, the Agent should produce a list of selected tools based on available integrations.
**Validates: Requirements 3.3**

**Property 12: Parallel tool execution**
*For any* set of selected tools, the Tool Executor Node should execute them concurrently using asyncio.
**Validates: Requirements 3.4**

**Property 13: Synthesizer generates responses**
*For any* completed tool execution results, the Synthesizer Node should generate a response using Llama 3 via Groq.
**Validates: Requirements 3.5**

**Property 14: Token streaming via SSE**
*For any* response generated by the Synthesizer Node, the Backend should stream tokens via Server-Sent Events.
**Validates: Requirements 3.6**

**Property 15: Incremental token rendering**
*For any* SSE token stream received by the Frontend, tokens should be rendered incrementally in the chat interface.
**Validates: Requirements 3.7**

### Source Attribution Properties

**Property 16: Source metadata inclusion**
*For any* tool result returned by the Agent, the result should include source metadata (tool, title, subtitle, status).
**Validates: Requirements 4.1**

**Property 17: Source card rendering**
*For any* source metadata available, the Frontend should display source cards in a grid layout.
**Validates: Requirements 4.2**

**Property 18: Source card completeness**
*For any* displayed source card, it should contain tool icon, title, subtitle, and status badge.
**Validates: Requirements 4.3**

**Property 19: Multi-source grid layout**
*For any* response with multiple sources, source cards should be organized in a 2x2 grid layout.
**Validates: Requirements 4.4**

**Property 20: Integration attribution**
*For any* source card displayed, it should clearly indicate which integration the result originated from.
**Validates: Requirements 4.5**

### Tool Authentication Properties

**Property 21: Drive tool authentication**
*For any* DriveSearchTool invocation, the tool should use the user's stored OAuth token to call the Google Drive API.
**Validates: Requirements 5.1**

**Property 22: Drive result completeness**
*For any* Drive search results, the returned data should include file names, content snippets, and metadata.
**Validates: Requirements 5.3**

**Property 23: Drive token refresh**
*For any* expired OAuth token during Drive search, the tool should refresh the token using the stored refresh token.
**Validates: Requirements 5.4**

**Property 24: Drive result formatting**
*For any* Drive API response, the tool should format results for consumption by the Synthesizer Node.
**Validates: Requirements 5.5**

**Property 25: Gmail tool authentication**
*For any* GmailSearchTool invocation, the tool should use the user's stored OAuth token to call the Gmail API.
**Validates: Requirements 6.1**

**Property 26: Gmail result completeness**
*For any* Gmail search results, the returned data should include thread subjects, sender information, and message content.
**Validates: Requirements 6.3**

**Property 27: Gmail token refresh**
*For any* expired OAuth token during Gmail search, the tool should refresh the token using the stored refresh token.
**Validates: Requirements 6.4**

**Property 28: Gmail result formatting**
*For any* Gmail API response, the tool should format results for consumption by the Synthesizer Node.
**Validates: Requirements 6.5**

**Property 29: Calendar tool authentication**
*For any* CalendarFetchTool invocation, the tool should use the user's stored OAuth token to call the Google Calendar API.
**Validates: Requirements 7.1**

**Property 30: Calendar result completeness**
*For any* Calendar fetch results, the returned data should include event titles, times, attendees, and descriptions.
**Validates: Requirements 7.3**

**Property 31: Calendar token refresh**
*For any* expired OAuth token during Calendar fetch, the tool should refresh the token using the stored refresh token.
**Validates: Requirements 7.4**

**Property 32: Calendar result formatting**
*For any* Calendar API response, the tool should format results for consumption by the Synthesizer Node.
**Validates: Requirements 7.5**

**Property 33: Notion tool authentication**
*For any* NotionSearchTool invocation, the tool should use the user's stored OAuth token to call the Notion API.
**Validates: Requirements 8.1**

**Property 34: Notion result completeness**
*For any* Notion search results, the returned data should include page titles, content blocks, and metadata.
**Validates: Requirements 8.3**

**Property 35: Notion token refresh**
*For any* expired OAuth token during Notion search, the tool should refresh the token using the stored refresh token.
**Validates: Requirements 8.4**

**Property 36: Notion result formatting**
*For any* Notion API response, the tool should format results for consumption by the Synthesizer Node.
**Validates: Requirements 8.5**

**Property 37: Slack tool authentication**
*For any* SlackSearchTool invocation, the tool should use the user's stored OAuth token to call the Slack Web API.
**Validates: Requirements 9.1**

**Property 38: Slack result completeness**
*For any* Slack search results, the returned data should include message content, channel names, sender information, and timestamps.
**Validates: Requirements 9.3**

**Property 39: Slack token refresh**
*For any* expired OAuth token during Slack search, the tool should refresh the token using the stored refresh token.
**Validates: Requirements 9.4**

**Property 40: Slack result formatting**
*For any* Slack API response, the tool should format results for consumption by the Synthesizer Node.
**Validates: Requirements 9.5**

### Semantic Search Properties

**Property 41: Embedding generation for documents**
*For any* document retrieved from Drive or Notion, the system should generate embeddings using OpenAI text-embedding-3-small.
**Validates: Requirements 10.1**

**Property 42: Embedding persistence**
*For any* generated embedding, the system should store the vector in Pinecone with associated document metadata.
**Validates: Requirements 10.2**

**Property 43: Semantic search triggering**
*For any* user query requiring semantic search, the Agent should query Pinecone for similar documents.
**Validates: Requirements 10.3**

**Property 44: Semantic result integration**
*For any* Pinecone results returned, the Agent should include them in the tool execution results.
**Validates: Requirements 10.4**

**Property 45: Semantic result synthesis**
*For any* semantic search results available, the Synthesizer Node should incorporate them into the final response.
**Validates: Requirements 10.5**

### Filtering Properties

**Property 46: Filter pill highlighting**
*For any* filter pill clicked by the user, the Frontend should highlight the selected filter.
**Validates: Requirements 11.2**

**Property 47: Filter preference transmission**
*For any* active filter, the Frontend should include the filter preference in the chat message request.
**Validates: Requirements 11.3**

**Property 48: Filter enforcement in routing**
*For any* filter preference received by the Router Node, the Agent should restrict tool selection to the specified integration.
**Validates: Requirements 11.4**

**Property 49: Filtered result display**
*For any* filtered results returned, the Frontend should display only source cards matching the active filter.
**Validates: Requirements 11.5**

### Integration Status Properties

**Property 50: Integration list rendering**
*For any* list of fetched integrations, the Frontend should display each integration in the sidebar panel.
**Validates: Requirements 12.2**

**Property 51: Connected integration indicator**
*For any* connected integration, the system should display a green status indicator.
**Validates: Requirements 12.3**

**Property 52: Disconnected integration indicator**
*For any* disconnected integration, the system should display a grey status indicator.
**Validates: Requirements 12.4**

**Property 53: Real-time status updates**
*For any* integration status change, the Frontend should update the status indicator in real-time.
**Validates: Requirements 12.5**

### Conversation History Properties

**Property 54: User message persistence**
*For any* user message sent, the system should store it in the messages table with role, content, and sources.
**Validates: Requirements 13.1**

**Property 55: Agent response persistence**
*For any* agent response generated, the system should store it in the messages table.
**Validates: Requirements 13.2**

**Property 56: Message history retrieval**
*For any* conversation opened, the system should fetch message history via GET /api/conversations/:id/messages.
**Validates: Requirements 13.3**

**Property 57: Chronological message ordering**
*For any* fetched message history, the Frontend should display messages in chronological order.
**Validates: Requirements 13.4**

**Property 58: Conversation creation**
*For any* new conversation initiated, the system should create a conversation record via POST /api/conversations.
**Validates: Requirements 13.5**

### UI Feedback Properties

**Property 59: Typing indicator on send**
*For any* message sent by the user, the Frontend should display an animated typing indicator.
**Validates: Requirements 14.1**

**Property 60: Typing indicator during stream start**
*For any* SSE stream that begins, the Frontend should continue displaying the typing indicator.
**Validates: Requirements 14.2**

**Property 61: Typing indicator dismissal on token**
*For any* first token arrival, the Frontend should hide the typing indicator and begin rendering tokens.
**Validates: Requirements 14.3**

**Property 62: Complete response display**
*For any* completed stream, the Frontend should display the complete response with source cards.
**Validates: Requirements 14.4**

**Property 63: Error handling with indicator**
*For any* error that occurs, the Frontend should hide the typing indicator and display an error message.
**Validates: Requirements 14.5**

### Suggestion Interaction Properties

**Property 64: Suggestion chip population**
*For any* suggestion chip clicked, the Frontend should populate the input field with the suggestion text.
**Validates: Requirements 15.4**

**Property 65: Automatic suggestion submission**
*For any* suggestion selected, the Frontend should submit the message automatically.
**Validates: Requirements 15.5**

### API Security Properties

**Property 66: JWT header inclusion**
*For all* API requests from the Frontend, the system should include the JWT token in the Authorization header.
**Validates: Requirements 17.1**

**Property 67: JWT validation on requests**
*For all* API requests received by the Backend, the system should validate the JWT token.
**Validates: Requirements 17.2**

**Property 68: Unauthorized response on invalid token**
*For any* invalid or missing JWT token, the Backend should return a 401 Unauthorized response.
**Validates: Requirements 17.3**

**Property 69: User extraction on valid token**
*For any* valid JWT token, the Backend should extract the user ID and process the request.
**Validates: Requirements 17.4**

**Property 70: Automatic OAuth token refresh**
*For any* expired OAuth token, the Backend should refresh it automatically using the stored refresh token.
**Validates: Requirements 17.5**

### LLM Configuration Properties

**Property 71: ChatGroq usage**
*For all* response generation by the Synthesizer Node, the Agent should use the ChatGroq class from langchain_groq.
**Validates: Requirements 18.1**

**Property 72: Llama 3 model specification**
*For all* ChatGroq calls, the Agent should specify the model llama3-70b-8192.
**Validates: Requirements 18.2**

**Property 73: Streaming mode enabled**
*For all* ChatGroq calls, the Agent should enable streaming mode.
**Validates: Requirements 18.3**

**Property 74: Token streaming to frontend**
*For any* tokens returned by Groq, the Backend should stream them to the Frontend via SSE.
**Validates: Requirements 18.4**

**Property 75: OpenAI embeddings for Pinecone**
*For all* embedding generation, the system should use OpenAI text-embedding-3-small exclusively for Pinecone vectors.
**Validates: Requirements 18.5**

**Property 76: User record persistence**
*For any* user created, the system should store the user record in the users table using SQLAlchemy.
**Validates: Requirements 19.5**

## Error Handling

### Authentication Errors

**JWT Token Errors:**
- Invalid token format: Return 401 with error message "Invalid token format"
- Expired token: Return 401 with error message "Token expired"
- Missing token: Return 401 with error message "Authentication required"

**OAuth Errors:**
- OAuth flow cancellation: Redirect to onboarding with error message "Authentication cancelled"
- OAuth token refresh failure: Mark integration as disconnected, notify user to reconnect
- Invalid OAuth state: Return 400 with error message "Invalid OAuth state"

### Tool Execution Errors

**API Call Failures:**
- Network timeout: Retry up to 3 times with exponential backoff, then return error to synthesizer
- Rate limiting: Wait for rate limit reset, then retry
- API authentication failure: Attempt token refresh, if refresh fails mark integration as disconnected
- API returns 4xx error: Log error, return empty results to synthesizer
- API returns 5xx error: Retry up to 3 times, then return error to synthesizer

**Tool-Specific Errors:**
- Drive API quota exceeded: Return error message to user suggesting to try again later
- Gmail API insufficient permissions: Notify user to reconnect with required scopes
- Calendar API not found: Return empty results
- Notion API workspace access revoked: Mark integration as disconnected
- Slack API token revoked: Mark integration as disconnected

### Agent Errors

**Router Node Errors:**
- No tools selected: Default to searching all connected integrations
- Invalid filter specified: Ignore filter and search all integrations

**Tool Executor Node Errors:**
- All tools fail: Return error message to synthesizer indicating no results available
- Partial tool failures: Continue with successful results, log failures

**Synthesizer Node Errors:**
- Groq API failure: Retry up to 3 times, if all fail return error message to user
- Streaming interrupted: Return partial response with error indicator
- Token generation timeout: Return error message after 30 seconds

### Database Errors

**Connection Errors:**
- Database connection failure: Retry connection up to 3 times, return 503 if all fail
- Transaction deadlock: Retry transaction up to 3 times

**Data Integrity Errors:**
- Duplicate user email: Return 409 with error message "User already exists"
- Foreign key violation: Return 400 with error message "Invalid reference"
- Constraint violation: Return 400 with descriptive error message

### Frontend Errors

**Network Errors:**
- API request timeout: Display error message "Request timed out, please try again"
- Network disconnection: Display error message "Network error, please check your connection"
- SSE connection lost: Attempt to reconnect, display error if reconnection fails

**State Errors:**
- Invalid conversation ID: Redirect to workspace with new conversation
- Missing user session: Redirect to login page
- Integration fetch failure: Display error message in sidebar

## Testing Strategy

### Unit Testing

**Frontend Unit Tests (Vitest + React Testing Library):**
- Component rendering tests for all UI components
- State management tests for Zustand stores
- Utility function tests for formatting, validation
- Mock API responses for integration testing
- SSE client tests with mock event streams

**Backend Unit Tests (pytest):**
- API endpoint tests with mock database
- Authentication middleware tests
- OAuth flow tests with mock providers
- Database model tests
- Service layer tests with mocked dependencies

**Agent Unit Tests (pytest):**
- Individual tool tests with mocked API responses
- LangGraph node tests with mock state
- Embedding service tests with mocked OpenAI API
- Pinecone integration tests with mock vector store

### Property-Based Testing

Property-based testing will be implemented using Hypothesis for Python backend and fast-check for TypeScript frontend. Each property test should run a minimum of 100 iterations.

**Backend Property Tests (Hypothesis):**
- Test JWT token generation and validation with random user IDs
- Test OAuth token refresh logic with random expiration times
- Test tool result formatting with random API responses
- Test message persistence with random message content
- Test filter enforcement with random filter values

**Frontend Property Tests (fast-check):**
- Test source card rendering with random source metadata
- Test message ordering with random message lists
- Test filter pill state with random filter selections
- Test typing indicator timing with random token streams

**Agent Property Tests (Hypothesis):**
- Test router tool selection with random queries and integration sets
- Test parallel tool execution with random tool combinations
- Test synthesizer output with random tool results
- Test semantic search with random document embeddings

### Integration Testing

**End-to-End Flow Tests:**
- Complete authentication flow from login to workspace
- Complete onboarding flow with multiple integrations
- Complete chat flow from user message to streamed response
- OAuth token refresh during tool execution
- Semantic search integration with Pinecone

**API Integration Tests:**
- Test all API endpoints with real database
- Test SSE streaming with real agent
- Test OAuth callbacks with mock providers
- Test JWT authentication across all endpoints

### Performance Testing

**Response Time Targets:**
- API authentication: < 100ms
- Tool execution (single tool): < 2s
- Tool execution (parallel, 3 tools): < 3s
- First token from synthesizer: < 1s
- Complete response streaming: < 10s

**Load Testing:**
- Concurrent users: Support 100 concurrent chat sessions
- Database connections: Pool size of 20 connections
- API rate limiting: 100 requests per minute per user

## Deployment Considerations

### Environment Configuration

**Frontend Environment Variables:**
```
VITE_API_BASE_URL=http://localhost:8000
VITE_GOOGLE_CLIENT_ID=<google_client_id>
```

**Backend Environment Variables:**
```
GROQ_API_KEY=<groq_api_key>
OPENAI_API_KEY=<openai_api_key>
PINECONE_API_KEY=<pinecone_api_key>
PINECONE_INDEX=<pinecone_index_name>
GOOGLE_CLIENT_ID=<google_client_id>
GOOGLE_CLIENT_SECRET=<google_client_secret>
NOTION_CLIENT_ID=<notion_client_id>
NOTION_CLIENT_SECRET=<notion_client_secret>
SLACK_CLIENT_ID=<slack_client_id>
SLACK_CLIENT_SECRET=<slack_client_secret>
DATABASE_URL=sqlite:///./omni_copilot.db
JWT_SECRET=<random_secret_key>
```

### Database Migrations

- Use Alembic for SQLAlchemy migrations
- Initial migration creates all tables
- Subsequent migrations handle schema changes
- Backup database before running migrations in production

### Security Considerations

**Token Storage:**
- OAuth tokens encrypted at rest in database
- JWT secret stored in environment variable, never committed
- Refresh tokens stored securely, never exposed to frontend

**API Security:**
- All endpoints except /auth require JWT authentication
- CORS configured to allow only frontend origin
- Rate limiting on all endpoints
- Input validation using Pydantic models

**OAuth Security:**
- State parameter validated in OAuth callbacks
- Redirect URIs whitelisted in OAuth provider settings
- Scopes requested are minimal required for functionality

### Monitoring and Logging

**Application Logging:**
- Log all authentication attempts
- Log all OAuth flows (success and failure)
- Log all tool executions with timing
- Log all API errors with stack traces

**Metrics to Track:**
- Average response time per tool
- Token refresh success rate
- Agent success rate (queries with results vs. no results)
- User engagement (messages per session)

### Scalability Considerations

**Current Architecture (MVP):**
- SQLite database suitable for < 1000 users
- Single FastAPI instance
- Synchronous tool execution per user

**Future Scaling:**
- Migrate to PostgreSQL for > 1000 users
- Add Redis for session caching
- Implement background job queue for tool execution
- Deploy multiple FastAPI instances behind load balancer
- Implement WebSocket for bidirectional communication
