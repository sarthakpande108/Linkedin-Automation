import os
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from tavily import TavilyClient
import google.generativeai as genai

from send_email import send_linkedin_post_email

load_dotenv()
TAVILY_API_KEY = os.environ["TAVILY_API_KEY"]
GOOGLE_API_KEY = os.environ["GOOGLE_API_KEY"]

tavily = TavilyClient(api_key=TAVILY_API_KEY)
genai.configure(api_key=GOOGLE_API_KEY)
gemini = genai.GenerativeModel("gemini-2.0-flash")


class GraphState(TypedDict):
    messages: Annotated[list, add_messages]


def search_tech_news(state: GraphState) -> GraphState:
    results = tavily.search(
        topic="finance",
        query="Top stock market news today for India",
        search_depth="advanced",
        max_results=5,
        country="india",
    )
    combined_content = "\n\n".join(
        f"{item['title']}:\n{item['content']}" for item in results["results"]
    )
    return {"messages": [{"role": "system", "content": combined_content}]}


def summarize_one_topic(state: GraphState) -> GraphState:
    all_news = state["messages"][-1].content
    prompt = f"""You are a professional financial analyst.
Choose the most interesting and trending item from these India-focused
financial news articles. Summarise it in 8-10 sentences for a professional
audience.

{all_news}
"""
    response = gemini.generate_content(prompt)
    return {"messages": [{"role": "assistant", "content": response.text.strip()}]}


def linkedin_post_node(state: GraphState) -> GraphState:
    summary = state["messages"][-1].content
    prompt = f"""Write a professional LinkedIn post based on this summary:

{summary}

Use a professional, engaging tone. Include 5-8 relevant hashtags and
return only the post content.
"""
    response = gemini.generate_content(prompt)
    return {"messages": [{"role": "assistant", "content": response.text.strip()}]}


builder = StateGraph(GraphState)
builder.add_node("search_news", search_tech_news)
builder.add_node("summarize_topic", summarize_one_topic)
builder.add_node("linkedin_post", linkedin_post_node)
builder.set_entry_point("search_news")
builder.add_edge("search_news", "summarize_topic")
builder.add_edge("summarize_topic", "linkedin_post")
builder.add_edge("linkedin_post", END)
graph = builder.compile()


if __name__ == "__main__":
    print("Generating a draft from current Indian market news...")
    output = graph.invoke({"messages": []})
    final_post = output["messages"][-1].content
    print("\n" + "=" * 60)
    print(final_post)
    print("=" * 60)
    send_linkedin_post_email(final_post)
