TOOLS = [
    {
        "type": "function",
        "name": "get_order_status",
        "description": "Get order status and shipping info by order ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID, e.g. 1024 or ORD-10001"},
            },
            "required": ["order_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "create_return_request",
        "description": "Create a return request by order ID and reason (must be eligible under policy).",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string"},
                "reason": {"type": "string", "description": "Reason, e.g. damaged / wrong size / not needed"},
            },
            "required": ["order_id", "reason"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "kb_search",
        "description": "Search the knowledge base for policy/FAQ snippets to answer questions.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "k": {"type": "integer", "description": "Number of results, default 3"},
            },
            "required": ["query", "k"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "create_ticket",
        "description": "Escalate to human support and create a ticket (for high-risk / angry / tool failures).",
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {"type": "string"},
                "user_message": {"type": "string"},
                "priority": {"type": "string", "enum": ["low", "normal", "high"]},
            },
            "required": ["summary", "user_message", "priority"],
            "additionalProperties": False,
        },
        "strict": True,
    },
     {
        "type": "function",
        "name": "get_product",
        "description": "Get product information by product ID (name, price, stock, coupon).",
        "parameters": {
            "type": "object",
            "properties": {
                "product_id": {"type": "string", "description": "Product ID, e.g. 1"},
            },
            "required": ["product_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]
