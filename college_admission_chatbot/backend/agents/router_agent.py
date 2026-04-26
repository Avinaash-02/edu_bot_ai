from langchain_core.runnables import RunnableLambda

def _route(mode: str):
    """Internal function to handle logic."""
    if mode == "chat":
        return "chat_routes"
    elif mode == "checklist":
        return "checklist_routes"
    return "unknown"

# A basic LangChain runnable for routing logic
router_runnable = RunnableLambda(_route)

def route_request(mode: str):
    """
    Determines how to route the incoming request using LangChain Runnables.
    """
    return router_runnable.invoke(mode)
