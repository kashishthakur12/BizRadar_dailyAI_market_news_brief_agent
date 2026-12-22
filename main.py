import sys
from typing import TypedDict
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from radar.collect import collect_all
from radar.dedupe import dedupe
from radar.classify import classify
from radar.db import save
from radar.brief import make_brief

class State(TypedDict, total=False):
    items: list
    brief: str

def collect_node(s): return {"items": collect_all()}
def dedupe_node(s): return {"items": dedupe(s["items"])}
def classify_node(s): return {"items": classify(s["items"])}
def store_node(s):
    save(s["items"])
    print(f"  stored {len(s['items'])} new items")
    return {}
def brief_node(s): return {"brief": make_brief()}

def build():
    g = StateGraph(State)
    steps = [("collect", collect_node), ("dedupe", dedupe_node), ("classify", classify_node),
             ("store", store_node), ("report", brief_node)]
    prev = START
    for name, fn in steps:
        g.add_node(name, fn)
        g.add_edge(prev, name)
        prev = name
    g.add_edge(prev, END)
    return g.compile()

if __name__ == "__main__":
    load_dotenv()
    sys.stdout.reconfigure(encoding="utf-8")
    print(build().invoke({})["brief"])
