import json
import logging
from openai import OpenAI

from core.config import settings
from services.prompts import SYSTEM_INSTRUCTIONS
from services.toolspecs import TOOLS

from tools.orders import get_order_status
from tools.returns import create_return_request
from tools.products import get_product_info
from tools.kb_faiss import kb_search  
from tools.handoff import create_ticket


TOOL_IMPL = {
    "get_order_status": lambda args: get_order_status(order_id=args["order_id"]),
    "create_return_request": lambda args: create_return_request(order_id=args["order_id"], reason=args["reason"]),
    "get_product": lambda args: get_product_info(product_id=args["product_id"]),
    "kb_search": lambda args: kb_search(query=args["query"], k=args.get("k", 3)),
    "create_ticket": lambda args: create_ticket(
        summary=args["summary"],
        user_message=args["user_message"],
        priority=args["priority"],
    ),
}


class CustomerServiceAgent:
    def __init__(self):
        if settings.llm_provider != "openai":
            raise ValueError("This agent requires llm_provider=openai")
        if not settings.openai_api_key:
            raise ValueError("Missing OPENAI_API_KEY in .env")

        self.client = OpenAI(api_key=settings.openai_api_key)

    def run(self, messages: list[dict], max_tool_rounds: int = 3) -> tuple[str, list[dict]]:
        """
        messages: [{"role": "user"|"assistant", "content": "..."}]
        returns: (final_text, updated_input_list_for_storage)
        """

        input_list = [{"role": "system", "content": SYSTEM_INSTRUCTIONS}] + messages

        resp = self.client.responses.create(
            model=settings.llm_model,
            tools=TOOLS,
            input=input_list,
        )
        input_list += resp.output

        tool_rounds = 0
        while tool_rounds < max_tool_rounds:
            tool_calls = [x for x in resp.output if getattr(x, "type", None) == "function_call"]
            if not tool_calls:
                break

            # Execute tool calls
            for call in tool_calls:
                name = call.name
                try:
                    args = json.loads(call.arguments or "{}")
                    logging.info(f"Tool call: {name} args={args}")

                    if name not in TOOL_IMPL:
                        out = {"ok": False, "error": f"Unknown tool: {name}"}
                    else:
                        out = TOOL_IMPL[name](args)

                except Exception as e:
                    out = {"ok": False, "error": str(e)}

                input_list.append(
                    {
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": json.dumps(out, ensure_ascii=False),
                    }
                )

            tool_rounds += 1

            resp = self.client.responses.create(
                model=settings.llm_model,
                tools=TOOLS,
                input=input_list,
                instructions=(
                    "Answer the user based ONLY on tool outputs or knowledge base snippets. "
                    "If the tools returned no relevant info, say you don't know and ask what you need. "
                    "Do not fabricate."
                ),
            )
            input_list += resp.output

        final_text = resp.output_text or "I don’t know. Could you provide more details?"
        return final_text, input_list
