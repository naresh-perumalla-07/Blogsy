from langchain_core.messages import HumanMessage, SystemMessage

from src.states.blogstate import Blog, BlogState


class BlogNode:
    def __init__(self, llm) -> None:
        self.llm = llm

    def title_creation(self, state: BlogState) -> dict:
        prompt = """
        You are an expert blog strategist.
        Generate one striking, SEO-friendly blog title for the topic: {topic}.
        Keep it concise, specific, and aligned with a {tone} tone.
        Return only the title text.
        """

        messages = [SystemMessage(content=prompt.format(topic=state["topic"], tone=state["tone"]))]
        response = self.llm.invoke(messages)
        return {"blog": {"title": response.content.strip(), "content": ""}}

    def content_generation(self, state: BlogState) -> dict:
        length_targets = {
            "short": "700-900 words",
            "medium": "1100-1400 words",
            "long": "1600-2000 words",
        }
        requested_length = length_targets.get(state["length"], "1100-1400 words")
        system_prompt = """
        You are an expert blog writer.
        Write a polished markdown blog post about "{topic}".
        Requirements:
        - Use a {tone} tone
        - Target length: {requested_length}
        - Add a compelling introduction
        - Use descriptive section headings
        - Include practical insights, examples, and a strong conclusion
        - Make it portfolio-quality and engaging to read
        """
        messages = [
            SystemMessage(
                content=system_prompt.format(
                    topic=state["topic"],
                    tone=state["tone"],
                    requested_length=requested_length,
                )
            ),
            HumanMessage(content=f"Title: {state['blog']['title']}"),
        ]
        response = self.llm.invoke(messages)
        return {
            "blog": {
                "title": state["blog"]["title"],
                "content": response.content.strip(),
            }
        }

    def translation(self, state: BlogState) -> dict:
        translation_prompt = """
        Translate the following markdown blog into {current_language}.
        Preserve headings, emphasis, and markdown formatting.
        Keep the meaning accurate and the tone natural.

        BLOG TITLE:
        {blog_title}

        BLOG CONTENT:
        {blog_content}
        """
        messages = [
            SystemMessage(
                content="You are a professional translator who preserves structure, tone, and readability."
            ),
            HumanMessage(
                content=translation_prompt.format(
                    current_language=state["current_language"],
                    blog_title=state["blog"]["title"],
                    blog_content=state["blog"]["content"],
                )
            ),
        ]
        translated_blog = self.llm.with_structured_output(Blog).invoke(messages)
        return {
            "blog": {
                "title": translated_blog.title.strip(),
                "content": translated_blog.content.strip(),
            }
        }

    def route_decision(self, state: BlogState) -> str:
        language = state["current_language"].strip().lower()
        if language and language != "english":
            return "translate"
        return "default"
