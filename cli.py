import json
import typer
from core.config import settings
from core.logging import setup_logging
from tools.orders import get_order, get_order_status
from tools.returns import create_return_request, get_return_status 
from tools.support_chat import chat
from services.memory_store import PostgresMemoryStore

app = typer.Typer(help="E-commerce Intelligent Customer Service Bot (CLI-first)")

order_app = typer.Typer(help="Order operations")
return_app = typer.Typer(help="Return operations")
mem_app = typer.Typer(help="Conversation memory operations")

@order_app.command("get")
def order_get(order_id: int):
    setup_logging()
    typer.echo(json.dumps(get_order(order_id), ensure_ascii=False, indent=2))

@order_app.command("status")
def order_status(order_id: int):
    setup_logging()
    typer.echo(json.dumps(get_order_status(order_id), ensure_ascii=False, indent=2))

@return_app.command("create")
def return_create(order_id: int, reason: str = typer.Option("not_needed", "--reason")):
    setup_logging()
    typer.echo(json.dumps(create_return_request(order_id, reason), ensure_ascii=False, indent=2))

@return_app.command("status")
def return_status(rma_id: str):
    setup_logging()
    typer.echo(json.dumps(get_return_status(rma_id), ensure_ascii=False, indent=2))

@app.command("chat")
def chat_cmd(
    message: str = typer.Argument(..., help="User message"),
    mode: str = typer.Option("chain", help="Reserved for future (agent/chain)."),
    k: int = typer.Option(3, help="Top-k docs for RAG"),
    model: str = typer.Option("gpt-4o-mini", help="LLM model name"),
):
    setup_logging()
    result = chat(message=message, mode=mode, k=k, model=model)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))

@mem_app.command("show")
def mem_show():
    setup_logging()
    mem = PostgresMemoryStore(settings.memory_path)
    typer.echo(json.dumps(mem.load(), ensure_ascii=False, indent=2))

@mem_app.command("clear")
def mem_clear():
    setup_logging()
    mem = PostgresMemoryStore(settings.memory_path)
    mem.clear()
    typer.echo("Memory cleared.")

app.add_typer(order_app, name="order")
app.add_typer(return_app, name="return")
app.add_typer(mem_app, name="memory")

if __name__ == "__main__":
    app()
