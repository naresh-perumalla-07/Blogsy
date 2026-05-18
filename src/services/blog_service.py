from datetime import datetime, timezone
from math import ceil

from src.db.mongo import get_collection
from src.graphs.graph_builder import GraphBuilder
from src.llms.groqllm import GroqLLM
from src.schemas.blog import (
    BlogCreateRequest,
    BlogData,
    BlogHistoryItem,
    BlogHistoryResponse,
    BlogResponse,
)


class BlogGenerationService:
    def __init__(self) -> None:
        llm = GroqLLM().get_llm()
        self.graph = GraphBuilder(llm).setup_graph()

    def generate_blog(self, payload: BlogCreateRequest) -> BlogResponse:
        topic = payload.topic.strip()
        if not topic:
            raise ValueError("Topic is required.")

        initial_state = {
            "topic": topic,
            "tone": payload.tone,
            "length": payload.length,
            "current_language": payload.language,
            "blog": {"title": "", "content": ""},
        }
        try:
            state = self.graph.invoke(initial_state)
        except Exception as exc:
            raise RuntimeError(f"Blog generation failed: {exc}") from exc

        content = state["blog"]["content"].strip()
        title = state["blog"]["title"].strip()
        created_at = datetime.now(timezone.utc)

        blog_data = BlogData(
            title=title,
            content=content,
            summary=self._build_summary(content),
            reading_time_minutes=max(1, ceil(len(content.split()) / 220)),
            topic=topic,
            language=payload.language,
            tone=payload.tone,
            length=payload.length,
            created_at=created_at,
        )

        self._save_blog(blog_data)
        return BlogResponse(message="Blog generated successfully.", data=blog_data)

    def generate_blog_from_form(
        self,
        topic: str,
        language: str,
        tone: str,
        length: str,
    ) -> BlogResponse:
        payload = BlogCreateRequest(
            topic=topic,
            language=language,
            tone=tone,
            length=length,
        )
        return self.generate_blog(payload)

    def list_history(self, limit: int = 10) -> BlogHistoryResponse:
        return self.list_history_static(limit)

    @staticmethod
    def list_history_static(limit: int = 10) -> BlogHistoryResponse:
        collection = get_collection("blogs")
        if collection is None:
            return BlogHistoryResponse(items=[])

        items: list[BlogHistoryItem] = []
        for record in collection.find({}, sort=[("created_at", -1)], limit=limit):
            items.append(
                BlogHistoryItem(
                    id=str(record["_id"]),
                    title=record["title"],
                    content=record["content"],
                    summary=record["summary"],
                    reading_time_minutes=record["reading_time_minutes"],
                    topic=record["topic"],
                    language=record["language"],
                    tone=record["tone"],
                    length=record["length"],
                    created_at=record["created_at"],
                )
            )

        return BlogHistoryResponse(items=items)

    def _save_blog(self, blog_data: BlogData) -> None:
        collection = get_collection("blogs")
        if collection is None:
            return

        collection.insert_one(blog_data.model_dump())

    @staticmethod
    def _build_summary(content: str) -> str:
        summary = " ".join(content.replace("\n", " ").split())
        return summary[:220].rstrip() + ("..." if len(summary) > 220 else "")
