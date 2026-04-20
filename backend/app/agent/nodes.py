"""
LangGraph nodes for the agent workflow.
"""
import asyncio
import os
from typing import Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from .state import AgentState


# Initialize ChatGroq with llama-3.3-70b-versatile model and streaming enabled
# Make it optional for development
groq_api_key = os.getenv("GROQ_API_KEY")
print(f"[AGENT] GROQ_API_KEY configured: {bool(groq_api_key)}")

if groq_api_key:
    try:
        llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            streaming=True,
            api_key=groq_api_key
        )
        print("[AGENT] ChatGroq initialized successfully")
    except Exception as e:
        print(f"[AGENT ERROR] Failed to initialize ChatGroq: {e}")
        llm = None
else:
    print("[AGENT] Running in development mode without GROQ_API_KEY")
    llm = None  # Will use mock responses in development


def router_node(state: AgentState) -> AgentState:
    """
    Analyzes the user query and selects relevant tools.
    
    This node examines the query and determines which tools should be used
    to answer it, respecting any filter preferences.
    """
    query = state["query"]
    filter_pref = state.get("filter")
    
    print(f"[ROUTER] Processing query: {query}")
    print(f"[ROUTER] Filter preference: {filter_pref}")
    
    # Define available tools
    all_tools = ["drive_search", "gmail_search", "calendar_fetch", "notion_search", "slack_search", "send_email", "discord_search", "github"]
    
    # Map filters to tools
    filter_tool_map = {
        "docs": ["drive_search", "notion_search"],
        "mail": ["gmail_search", "send_email"],
        "calendar": ["calendar_fetch"],
        "all": all_tools
    }
    
    # If filter is specified, restrict tools
    if filter_pref and filter_pref in filter_tool_map:
        available_tools = filter_tool_map[filter_pref]
    else:
        available_tools = all_tools
    
    print(f"[ROUTER] Available tools: {available_tools}")
    
    # Use LLM to analyze query and select tools
    system_prompt = f"""You are a tool selection assistant. Given a user query, select which tools to use.
Available tools: {', '.join(available_tools)}

Tool descriptions:
- drive_search: Search Google Drive for files and documents
- gmail_search: Search Gmail for email threads
- calendar_fetch: Fetch Google Calendar events
- notion_search: Search Notion pages and databases
- slack_search: Search Slack messages
- send_email: Send an email via Gmail (use when user wants to send, compose, or email someone)
- discord_search: Search Discord servers, channels, and messages
- github: Access GitHub repositories (list, search, or summarize repos)

Respond with ONLY a comma-separated list of tool names to use. No explanation."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Query: {query}")
    ]
    
    try:
        if llm:
            print("[ROUTER] Using LLM for tool selection")
            response = llm.invoke(messages)
            selected_tools_str = response.content.strip()
        else:
            # Development mode: select all available tools
            print("[ROUTER] Development mode: selecting all available tools")
            selected_tools_str = ", ".join(available_tools)
        
        # Parse the response
        selected_tools = [
            tool.strip() 
            for tool in selected_tools_str.split(",") 
            if tool.strip() in available_tools
        ]
        
        # If no valid tools selected, default to all available
        if not selected_tools:
            selected_tools = available_tools
            
    except Exception as e:
        # On error, default to all available tools
        print(f"[ROUTER ERROR] {e}")
        selected_tools = available_tools
    
    print(f"[ROUTER] Selected tools: {selected_tools}")
    state["selected_tools"] = selected_tools
    return state


def tool_executor_node(state: AgentState) -> AgentState:
    """
    Executes selected tools in parallel using asyncio.
    
    This node runs all selected tools concurrently and collects their results.
    """
    from ..tools.gmail_search_tool import GmailSearchTool
    from ..tools.drive_search_tool import DriveSearchTool
    from ..tools.calendar_fetch_tool import CalendarFetchTool
    from ..tools.notion_search_tool import NotionSearchTool
    from ..tools.slack_search_tool import SlackSearchTool
    from ..tools.send_email_tool import SendEmailTool
    from ..tools.discord_search_tool import DiscordSearchTool
    from ..tools.github_tool import GitHubTool
    from ..database import SessionLocal
    from ..models.user import User
    
    selected_tools = state["selected_tools"]
    user_id = state["user_id"]
    query = state["query"]
    
    print(f"[TOOL_EXECUTOR] Executing tools: {selected_tools}")
    print(f"[TOOL_EXECUTOR] Query: {query}")
    
    # Get database session and user
    db = SessionLocal()
    try:
        from sqlalchemy.orm import joinedload
        user = db.query(User).options(joinedload(User.integrations)).filter(User.id == user_id).first()
        if not user:
            print(f"[TOOL_EXECUTOR ERROR] User {user_id} not found")
            state["tool_results"] = {"error": "User not found"}
            state["sources"] = []
            return state
        
        print(f"[TOOL_EXECUTOR] Found user: {user.email}")
        
        # Initialize tools - some expect user object, some expect user_id
        # We'll try to initialize each one and handle errors gracefully
        tool_map = {}
        
        # Try Gmail tool (expects db, user_id)
        try:
            tool_map["gmail_search"] = GmailSearchTool(db=db, user_id=user_id)
        except Exception as e:
            print(f"[TOOL_EXECUTOR] Could not initialize gmail_search: {e}")
        
        # Try Drive tool (expects user, db as fields)
        try:
            tool_map["drive_search"] = DriveSearchTool(user=user, db=db)
        except Exception as e:
            print(f"[TOOL_EXECUTOR] Could not initialize drive_search: {e}")
        
        # Try Calendar tool
        try:
            tool_map["calendar_fetch"] = CalendarFetchTool(db=db, user_id=user_id)
        except Exception as e:
            try:
                tool_map["calendar_fetch"] = CalendarFetchTool(user=user, db=db)
            except Exception as e2:
                print(f"[TOOL_EXECUTOR] Could not initialize calendar_fetch: {e2}")
        
        # Try Notion tool
        try:
            tool_map["notion_search"] = NotionSearchTool(db=db, user_id=user_id)
        except Exception as e:
            try:
                tool_map["notion_search"] = NotionSearchTool(user=user, db=db)
            except Exception as e2:
                print(f"[TOOL_EXECUTOR] Could not initialize notion_search: {e2}")
        
        # Try Slack tool
        try:
            tool_map["slack_search"] = SlackSearchTool(db=db, user_id=user_id)
        except Exception as e:
            try:
                tool_map["slack_search"] = SlackSearchTool(user=user, db=db)
            except Exception as e2:
                print(f"[TOOL_EXECUTOR] Could not initialize slack_search: {e2}")
        
        # Try Send Email tool
        try:
            tool_map["send_email"] = SendEmailTool(db=db, user_id=user_id)
        except Exception as e:
            print(f"[TOOL_EXECUTOR] Could not initialize send_email: {e}")
        
        # Try Discord tool
        try:
            tool_map["discord_search"] = DiscordSearchTool(db=db, user_id=user_id)
        except Exception as e:
            print(f"[TOOL_EXECUTOR] Could not initialize discord_search: {e}")
        
        # Try GitHub tool
        try:
            tool_map["github"] = GitHubTool(user=user, db=db)
        except Exception as e:
            print(f"[TOOL_EXECUTOR] Could not initialize github: {e}")
        
        print(f"[TOOL_EXECUTOR] Successfully initialized {len(tool_map)} tools: {list(tool_map.keys())}")
        
        def execute_tool(tool_name: str) -> Dict[str, Any]:
            """Execute a single tool."""
            try:
                print(f"[TOOL_EXECUTOR] Executing {tool_name}...")
                tool = tool_map.get(tool_name)
                if not tool:
                    print(f"[TOOL_EXECUTOR ERROR] Tool {tool_name} not found")
                    return {
                        "tool": tool_name,
                        "results": f"Tool {tool_name} not found",
                        "status": "error"
                    }
                
                # Special handling for send_email tool - extract parameters from query
                if tool_name == "send_email":
                    # Use LLM to extract email parameters
                    extract_prompt = f"""Extract email parameters from this query: "{query}"

Return ONLY a JSON object with these fields:
- to: recipient email address
- subject: email subject line
- body: email body content

If any field is missing, use reasonable defaults or ask for clarification.
Example: {{"to": "user@example.com", "subject": "Hello", "body": "Hi there!"}}"""
                    
                    try:
                        if llm:
                            extract_response = llm.invoke([HumanMessage(content=extract_prompt)])
                            import json
                            # Try to parse JSON from response
                            content = extract_response.content.strip()
                            # Remove markdown code blocks if present
                            if "```json" in content:
                                content = content.split("```json")[1].split("```")[0].strip()
                            elif "```" in content:
                                content = content.split("```")[1].split("```")[0].strip()
                            
                            params = json.loads(content)
                            result = tool._run(
                                to=params.get("to", ""),
                                subject=params.get("subject", ""),
                                body=params.get("body", "")
                            )
                        else:
                            result = "Send email tool requires GROQ_API_KEY to extract parameters"
                    except Exception as e:
                        print(f"[TOOL_EXECUTOR] Error extracting email parameters: {e}")
                        result = f"Could not extract email parameters from query. Please specify: recipient email, subject, and body."
                else:
                    # Run tool synchronously with query parameter
                    result = tool._run(query=query)
                
                print(f"[TOOL_EXECUTOR] {tool_name} completed successfully")
                
                return {
                    "tool": tool_name,
                    "results": result,
                    "status": "success"
                }
            except Exception as e:
                print(f"[TOOL_EXECUTOR ERROR] {tool_name} failed: {e}")
                return {
                    "tool": tool_name,
                    "results": f"Error: {str(e)}",
                    "status": "error"
                }
        
        # Execute all tools sequentially (can be parallelized later with proper async tools)
        results = [execute_tool(tool) for tool in selected_tools]
        
        # Collect results
        tool_results = {}
        sources = []
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                tool_name = selected_tools[i]
                tool_results[tool_name] = {"error": str(result)}
            else:
                tool_name = result["tool"]
                tool_results[tool_name] = result
                
                # Try to get structured sources from tool if available
                tool_instance = tool_map.get(tool_name)
                if tool_instance and hasattr(tool_instance, 'get_sources'):
                    try:
                        tool_sources = tool_instance.get_sources()
                        if tool_sources:
                            sources.extend(tool_sources)
                            print(f"[TOOL_EXECUTOR] Extracted {len(tool_sources)} sources from {tool_name}")
                    except Exception as e:
                        print(f"[TOOL_EXECUTOR] Could not extract sources from {tool_name}: {e}")
                
                # Fallback: create generic source if no structured sources
                if not sources or not any(s.get("tool") == tool_name for s in sources):
                    sources.append({
                        "tool": tool_name,
                        "title": f"Results from {tool_name.replace('_', ' ').title()}",
                        "subtitle": result.get("status", "success"),
                        "status": result.get("status", "success")
                    })
        
        print(f"[TOOL_EXECUTOR] Completed. Results from {len(tool_results)} tools, {len(sources)} sources")
        state["tool_results"] = tool_results
        state["sources"] = sources
        
    except Exception as e:
        print(f"[TOOL_EXECUTOR ERROR] Fatal error: {e}")
        import traceback
        print(traceback.format_exc())
        state["tool_results"] = {"error": str(e)}
        state["sources"] = []
    finally:
        db.close()
    
    return state


def synthesizer_node(state: AgentState) -> AgentState:
    """
    Combines tool results and generates a response using Llama 3 via Groq.
    
    This node takes all tool results and synthesizes them into a coherent
    response, streaming tokens as they are generated.
    """
    query = state["query"]
    tool_results = state["tool_results"]
    
    print(f"[SYNTHESIZER] Generating response for query: {query}")
    print(f"[SYNTHESIZER] Tool results: {list(tool_results.keys())}")
    
    # Construct prompt with query and tool results
    results_text = "\n\n".join([
        f"From {tool}:\n{result.get('results', result) if isinstance(result, dict) else str(result)}"
        for tool, result in tool_results.items()
    ])
    
    system_prompt = """You are a helpful AI assistant that synthesizes information from multiple sources.

FORMATTING RULES:
- When displaying email results, ALWAYS format as a structured markdown list
- Use this exact format for emails:

**📧 Email 1**
- **Subject:** [subject]
- **From:** [sender name]
- **Date:** [formatted date e.g. Mar 12, 2026]
- **Preview:** [one line summary]

**📧 Email 2**
- **Subject:** [subject]
- **From:** [sender name]
- **Date:** [formatted date e.g. Mar 12, 2026]
- **Preview:** [one line summary]

- Keep responses concise and structured
- Show maximum 5 results at a time
- Never write long paragraph explanations
- Always cite sources when relevant"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""Query: {query}

Tool Results:
{results_text}

Please provide a comprehensive answer based on these results.""")
    ]
    
    try:
        # Generate response with streaming
        if llm:
            print("[SYNTHESIZER] Using LLM to generate response")
            response = llm.invoke(messages)
            final_response = response.content
        else:
            # Development mode: create a simple response
            print("[SYNTHESIZER] Development mode: creating mock response")
            final_response = f"Based on your query '{query}', I found information from {len(tool_results)} sources. This is a development preview - configure GROQ_API_KEY for full AI responses."
        
        print(f"[SYNTHESIZER] Generated response length: {len(final_response)}")
    except Exception as e:
        print(f"[SYNTHESIZER ERROR] {e}")
        import traceback
        print(traceback.format_exc())
        final_response = f"I encountered an error while processing your request: {str(e)}"
    
    state["final_response"] = final_response
    return state
