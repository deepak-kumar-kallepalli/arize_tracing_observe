from enum import Enum


class SpanKind(str, Enum):
    AGENT = "AGENT"
    CHAIN = "CHAIN"
    LLM = "LLM"
    RETRIEVER = "RETRIEVER"
    TOOL = "TOOL"
    EMBEDDING = "EMBEDDING"
    RERANKER = "RERANKER"