# Implementation Plan

- [x] 1. Scaffold frontend project structure







  - Initialize Vite + React + TypeScript project
  - Set up folder structure: src/pages, src/components, src/stores, src/types, src/styles, src/api
  - Configure CSS modules in Vite config
  - Create global CSS variables file with dark theme colors (#080810, #111118, purple-to-teal gradient)
  - Set up React Router with routes for landing, login, onboarding, workspace
  - Install and configure Zustand for state management
  - Create TypeScript types for User, Integration, Conversation, Message, Source
  - _Requirements: 20.1, 20.2, 20.3, 20.4, 20.5_
-

- [x] 2. Scaffold backend project structure






  - Initialize Python project with FastAPI
  - Set up folder structure: app/models, app/services, app/api, app/agent, app/tools
  - Configure SQLAlchemy with SQLite database
  - Create database models: User, Integration, Conversation, Message
  - Create Pydantic schemas for API validation
  - Set up environment variable loading with python-dotenv
  - Initialize database with create_all()
  - _Requirements: 19.1, 19.2, 19.3, 19.4_

- [x] 2.1 Write property test for database models



  - **Property 2: User persistence completeness**
  - **Property 76: User record persistence**
  - **Validates: Requirements 1.4, 19.5**

- [x] 3. Implement Google OAuth authentication





  - Create AuthService with Google OAuth flow methods
  - Implement POST /api/auth/google endpoint to initiate OAuth
  - Implement GET /api/auth/google/callback endpoint to handle callback
  - Generate and return JWT token on successful authentication
  - Create JWT validation middleware for protected endpoints
  - Store user in database on first login
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 3.1 Write property test for JWT authentication


  - **Property 1: JWT creation on successful OAuth**
  - **Property 3: JWT inclusion in authenticated requests**
  - **Validates: Requirements 1.3, 1.5**

- [x] 3.2 Write property test for API security


  - **Property 66: JWT header inclusion**
  - **Property 67: JWT validation on requests**
  - **Property 68: Unauthorized response on invalid token**
  - **Property 69: User extraction on valid token**
  - **Validates: Requirements 17.1, 17.2, 17.3, 17.4**

- [x] 4. Build login page frontend





  - Create LoginPage component with centered card layout
  - Add Google OAuth sign-in button
  - Implement OAuth redirect handling
  - Store JWT token in authStore on successful login
  - Redirect to onboarding page after login
  - Apply dark theme styling with CSS modules
  - _Requirements: 1.1, 1.2, 2.1_

- [x] 5. Implement integration OAuth flows





  - Create IntegrationService with OAuth methods for each provider
  - Implement POST /api/integrations/connect/:provider endpoints (Google Drive, Gmail, Calendar, Notion, Slack)
  - Implement GET /api/integrations/callback/:provider endpoints
  - Store OAuth tokens (access_token, refresh_token, scope, expires_at) in integrations table
  - Implement GET /api/integrations endpoint to fetch user's connected integrations
  - _Requirements: 2.3, 2.4, 12.1_

- [x] 5.1 Write property test for OAuth token persistence


  - **Property 5: OAuth token persistence**
  - **Validates: Requirements 2.4**

- [x] 5.2 Write property test for token refresh


  - **Property 70: Automatic OAuth token refresh**
  - **Validates: Requirements 17.5**

- [x] 6. Build onboarding page frontend





  - Create OnboardingPage component with integration cards
  - Create IntegrationCard component showing provider logo, connect/skip buttons
  - Implement connect button click to initiate OAuth flow for each provider
  - Implement skip button to allow skipping integrations
  - Track connected integrations in integrationsStore
  - Enable continue button only when at least one integration is connected
  - Redirect to workspace on continue
  - Apply dark theme styling
  - _Requirements: 2.2, 2.3, 2.5, 2.6, 2.7_

- [x] 6.1 Write property test for onboarding validation


  - **Property 6: Skip allows progression**
  - **Property 7: Minimum integration requirement**
  - **Property 8: Workspace redirect on valid completion**
  - **Validates: Requirements 2.5, 2.6, 2.7**

- [x] 7. Build landing page




  - Create LandingPage component with all sections
  - Build Navbar with logo and "Get Started" CTA
  - Build Hero section with headline and subheadline
  - Build Integrations strip showing supported services with icons
  - Build App preview mockup section
  - Build Features grid with 6 feature cards (universal search, smart summaries, task extraction, context linking, privacy, 8+ integrations)
  - Build "How it works" section with 3 steps
  - Build final CTA section with "Get Started" button
  - Build Footer
  - Implement "Get Started" button navigation to login page
  - Apply dark theme styling with gradient accents
  - _Requirements: 16.1, 16.2, 16.3, 16.4, 16.5, 16.6_

- [x] 8. Build workspace UI shell





  - Create WorkspacePage component with layout structure
  - Create IconRailSidebar component with Chat, Search, Tasks, Integrations icons
  - Create IntegrationsPanelSidebar component displaying connected integrations list
  - Implement integration status indicators (green dot for connected, grey for disconnected)
  - Create ChatArea component with message list container
  - Create FilterPills component with All, Docs, Mail, Calendar pills
  - Create MessageBubble component for user and assistant messages
  - Create TypingIndicator component with animated dots
  - Create ChatInput component with textarea, attach button, gradient send button
  - Apply dark theme styling
  - _Requirements: 11.1, 12.2, 12.3, 12.4_

- [x] 8.1 Write property test for integration status display


  - **Property 50: Integration list rendering**
  - **Property 51: Connected integration indicator**
  - **Property 52: Disconnected integration indicator**
  - **Property 53: Real-time status updates**
  - **Validates: Requirements 12.2, 12.3, 12.4, 12.5**

- [x] 9. Implement LangGraph agent foundation






  - Install langchain, langgraph, langchain-groq packages
  - Create AgentState TypedDict with query, user_id, filter, selected_tools, tool_results, final_response, sources
  - Create router_node function that analyzes queries and selects tools
  - Create tool_executor_node function that runs tools in parallel with asyncio
  - Create synthesizer_node function that combines results
  - Build LangGraph state machine connecting the three nodes
  - Configure ChatGroq with model llama3-3b-8192 and streaming enabled
  - _Requirements: 3.2, 3.3, 3.4, 3.5, 18.1, 18.2, 18.3_

- [x] 9.1 Write property test for agent orchestration


  - **Property 10: Router receives all messages**
  - **Property 11: Router produces tool selections**
  - **Property 12: Parallel tool execution**
  - **Property 13: Synthesizer generates responses**
  - **Validates: Requirements 3.2, 3.3, 3.4, 3.5**

- [x] 9.2 Write property test for LLM configuration


  - **Property 71: ChatGroq usage**
  - **Property 72: Llama 3 model specification**
  - **Property 73: Streaming mode enabled**
  - **Validates: Requirements 18.1, 18.2, 18.3**

- [x] 10. Implement GmailSearchTool





  - Create GmailSearchTool class extending LangChain BaseTool
  - Implement _run method that fetches Gmail OAuth token from database
  - Call Gmail API v1 messages.list with search query
  - Fetch message details for each result
  - Handle token expiration with automatic refresh
  - Format results with subjects, senders, content for synthesizer
  - Return structured results with source metadata
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 10.1 Write property test for Gmail tool


  - **Property 25: Gmail tool authentication**
  - **Property 26: Gmail result completeness**
  - **Property 27: Gmail token refresh**
  - **Property 28: Gmail result formatting**
  - **Validates: Requirements 6.1, 6.3, 6.4, 6.5**

- [x] 11. Implement POST /api/chat endpoint with SSE streaming





  - Create ChatService with methods for conversation and message management
  - Implement POST /api/chat endpoint that accepts message, conversationId, filter
  - Validate JWT token and extract user_id
  - Pass message to LangGraph agent with user context
  - Stream agent response tokens via Server-Sent Events
  - Store user message and agent response in messages table
  - Return source metadata with response
  - _Requirements: 3.1, 3.6, 13.1, 13.2_

- [x] 11.1 Write property test for chat endpoint


  - **Property 9: Message routing to backend**
  - **Property 14: Token streaming via SSE**
  - **Property 54: User message persistence**
  - **Property 55: Agent response persistence**
  - **Validates: Requirements 3.1, 3.6, 13.1, 13.2**

- [x] 12. Wire chat frontend to backend with SSE





  - Create API client function for POST /api/chat with SSE handling
  - Implement sendMessage function in chatStore
  - Connect ChatInput send button to sendMessage
  - Implement SSE event listener to receive tokens
  - Render tokens incrementally in MessageBubble as they arrive
  - Show TypingIndicator while waiting for first token
  - Hide TypingIndicator when first token arrives
  - Display complete response with source cards when stream ends
  - Handle errors and display error messages
  - _Requirements: 3.7, 14.1, 14.2, 14.3, 14.4, 14.5_

- [x] 12.1 Write property test for frontend streaming


  - **Property 15: Incremental token rendering**
  - **Property 59: Typing indicator on send**
  - **Property 60: Typing indicator during stream start**
  - **Property 61: Typing indicator dismissal on token**
  - **Property 62: Complete response display**
  - **Property 63: Error handling with indicator**
  - **Validates: Requirements 3.7, 14.1, 14.2, 14.3, 14.4, 14.5**

- [x] 13. Implement source cards display





  - Create SourceCard component with tool icon, title, subtitle, status badge
  - Create SourceCardGrid component for 2x2 layout
  - Parse source metadata from agent response
  - Render SourceCardGrid below assistant message when sources are available
  - Display tool-specific icons for each source
  - Apply dark theme styling with surface colors
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [x] 13.1 Write property test for source cards


  - **Property 16: Source metadata inclusion**
  - **Property 17: Source card rendering**
  - **Property 18: Source card completeness**
  - **Property 19: Multi-source grid layout**
  - **Property 20: Integration attribution**
  - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

- [x] 14. Implement filter pills functionality





  - Add filter state to chatStore
  - Implement filter pill click handlers to update active filter
  - Highlight active filter pill with accent gradient
  - Include filter preference in POST /api/chat request
  - Update router_node to respect filter and restrict tool selection
  - Update frontend to filter displayed source cards by active filter
  - _Requirements: 11.2, 11.3, 11.4, 11.5_

- [x] 14.1 Write property test for filtering


  - **Property 46: Filter pill highlighting**
  - **Property 47: Filter preference transmission**
  - **Property 48: Filter enforcement in routing**
  - **Property 49: Filtered result display**
  - **Validates: Requirements 11.2, 11.3, 11.4, 11.5**

- [ ] 15. Implement DriveSearchTool
  - Create DriveSearchTool class extending LangChain BaseTool
  - Implement _run method that fetches Drive OAuth token from database
  - Call Google Drive API v3 files.list with search query
  - Handle token expiration with automatic refresh
  - Format results with file names, snippets, metadata for synthesizer
  - Return structured results with source metadata
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ] 15.1 Write property test for Drive tool
  - **Property 21: Drive tool authentication**
  - **Property 22: Drive result completeness**
  - **Property 23: Drive token refresh**
  - **Property 24: Drive result formatting**
  - **Validates: Requirements 5.1, 5.3, 5.4, 5.5**

- [ ] 16. Implement CalendarFetchTool
  - Create CalendarFetchTool class extending LangChain BaseTool
  - Implement _run method that fetches Calendar OAuth token from database
  - Call Google Calendar API v3 events.list with time range or search criteria
  - Handle token expiration with automatic refresh
  - Format results with event titles, times, attendees, descriptions for synthesizer
  - Return structured results with source metadata
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [ ] 16.1 Write property test for Calendar tool
  - **Property 29: Calendar tool authentication**
  - **Property 30: Calendar result completeness**
  - **Property 31: Calendar token refresh**
  - **Property 32: Calendar result formatting**
  - **Validates: Requirements 7.1, 7.3, 7.4, 7.5**

- [ ] 17. Implement NotionSearchTool
  - Create NotionSearchTool class extending LangChain BaseTool
  - Implement _run method that fetches Notion OAuth token from database
  - Call Notion API v1 search endpoint with query
  - Handle token expiration with automatic refresh
  - Format results with page titles, content blocks, metadata for synthesizer
  - Return structured results with source metadata
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [ ] 17.1 Write property test for Notion tool
  - **Property 33: Notion tool authentication**
  - **Property 34: Notion result completeness**
  - **Property 35: Notion token refresh**
  - **Property 36: Notion result formatting**
  - **Validates: Requirements 8.1, 8.3, 8.4, 8.5**

- [ ] 18. Implement SlackSearchTool
  - Create SlackSearchTool class extending LangChain BaseTool
  - Implement _run method that fetches Slack OAuth token from database
  - Call Slack Web API search.messages with query
  - Handle token expiration with automatic refresh
  - Format results with message content, channels, senders, timestamps for synthesizer
  - Return structured results with source metadata
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

- [ ] 18.1 Write property test for Slack tool
  - **Property 37: Slack tool authentication**
  - **Property 38: Slack result completeness**
  - **Property 39: Slack token refresh**
  - **Property 40: Slack result formatting**
  - **Validates: Requirements 9.1, 9.3, 9.4, 9.5**

- [ ] 19. Checkpoint - Ensure all tools are working
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 20. Implement Pinecone semantic search
  - Install pinecone-client and openai packages
  - Create EmbeddingService with generate_embedding, upsert_document, semantic_search methods
  - Use OpenAI text-embedding-3-small for generating embeddings
  - Initialize Pinecone client with API key and index name
  - Implement document embedding generation for Drive and Notion results
  - Implement semantic_search method to query Pinecone
  - Integrate semantic search into agent workflow
  - Update synthesizer to incorporate semantic results
  - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 18.5_

- [ ] 20.1 Write property test for semantic search
  - **Property 41: Embedding generation for documents**
  - **Property 42: Embedding persistence**
  - **Property 43: Semantic search triggering**
  - **Property 44: Semantic result integration**
  - **Property 45: Semantic result synthesis**
  - **Property 75: OpenAI embeddings for Pinecone**
  - **Validates: Requirements 10.1, 10.2, 10.3, 10.4, 10.5, 18.5**

- [ ] 21. Implement conversation history
  - Implement POST /api/conversations endpoint to create new conversation
  - Implement GET /api/conversations endpoint to list user's conversations
  - Implement GET /api/conversations/:id/messages endpoint to fetch message history
  - Update chatStore to fetch and display conversation list
  - Update ChatArea to load message history when conversation is opened
  - Display messages in chronological order
  - Create new conversation when user starts fresh chat
  - _Requirements: 13.3, 13.4, 13.5_

- [ ] 21.1 Write property test for conversation history
  - **Property 56: Message history retrieval**
  - **Property 57: Chronological message ordering**
  - **Property 58: Conversation creation**
  - **Validates: Requirements 13.3, 13.4, 13.5**

- [ ] 22. Implement suggestion chips
  - Create SuggestionChip component with pill styling
  - Display welcome message on new conversation start
  - Show suggestion chips below welcome message with examples: "Today's schedule", "Unread emails", "Slack this week"
  - Implement click handler to populate input field with suggestion text
  - Auto-submit message when suggestion is clicked
  - Apply dark theme styling with gradient hover effects
  - _Requirements: 15.1, 15.2, 15.3, 15.4, 15.5_

- [ ] 22.1 Write property test for suggestion interaction
  - **Property 64: Suggestion chip population**
  - **Property 65: Automatic suggestion submission**
  - **Validates: Requirements 15.4, 15.5**

- [ ] 23. Final checkpoint - End-to-end testing
  - Ensure all tests pass, ask the user if questions arise.
