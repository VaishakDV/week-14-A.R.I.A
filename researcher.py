import ollama
from tavily import TavilyClient
from knowledge_base import KnowledgeBase
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()


class Researcher:
    def __init__(self):
        self.tavily = TavilyClient(
            api_key=os.getenv("TAVILY_API_KEY")
        )
        self.kb = KnowledgeBase()
        self.model = "llama3.2"

    def generate_clarifying_options(self, topic):
        prompt = f"""You are a research assistant. A user wants to research: "{topic}"

Generate exactly 4 different research angles for this topic.
Return ONLY a JSON array with 4 strings, nothing else.
Example format: ["angle 1", "angle 2", "angle 3", "angle 4"]

Make each angle specific and distinct."""

        response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )

        text = response["message"]["content"].strip()

        try:
            import json
            start = text.find("[")
            end = text.rfind("]") + 1
            options = json.loads(text[start:end])
            return options[:4]
        except Exception:
            return [
                "Current state and recent developments",
                "Practical applications and use cases",
                "Key challenges and limitations",
                "Future outlook and predictions"
            ]

    def search(self, query, n_results=5):
        response = self.tavily.search(
            query=query,
            max_results=n_results
        )
        return response["results"]

    def research(self, topic, angle, progress_callback=None):
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        full_topic = f"{topic} — {angle}"

        if progress_callback:
            progress_callback("Generating search queries...")

        queries_prompt = f"""Generate 3 specific search queries for researching:
Topic: {topic}
Angle: {angle}

Return ONLY a JSON array with 3 search query strings.
Example: ["query 1", "query 2", "query 3"]"""

        queries_response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": queries_prompt}]
        )

        try:
            import json
            text = queries_response["message"]["content"].strip()
            start = text.find("[")
            end = text.rfind("]") + 1
            queries = json.loads(text[start:end])[:3]
        except Exception:
            queries = [
                f"{topic} {angle}",
                f"{topic} latest developments",
                f"{topic} key insights"
            ]

        all_results = []
        for i, query in enumerate(queries):
            if progress_callback:
                progress_callback(f"Searching: {query}")
            results = self.search(query)
            for r in results:
                self.kb.store(
                    topic=full_topic,
                    content=r["content"],
                    source_url=r["url"],
                    session_id=session_id
                )
                all_results.append(r)

        if progress_callback:
            progress_callback("Generating report...")

        context = "\n\n".join([
            f"[{r['url']}]\n{r['content']}"
            for r in all_results[:8]
        ])

        report_prompt = f"""You are a research analyst. Write a comprehensive research report.

Topic: {topic}
Angle: {angle}

Research findings:
{context}

Write a structured report with:
1. Executive Summary (2-3 sentences)
2. Key Findings (4-5 bullet points)
3. Detailed Analysis (3-4 paragraphs)
4. Sources

Be specific, cite sources, and focus on the {angle} angle."""

        report_response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": report_prompt}],
            options={"num_predict": 1000}
        )

        return report_response["message"]["content"], session_id

    def answer_question(self, question):
        chunks = self.kb.query(question)

        if not chunks:
            return "No relevant research found. Please research a topic first."

        context = "\n\n".join([
            f"[Topic: {c['topic']} | Source: {c['source']}]\n{c['text']}"
            for c in chunks
        ])

        prompt = f"""Answer this question using only the research below.
Always cite your sources.
If the answer isn't in the research, say so clearly.

Question: {question}

Research:
{context}"""

        response = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            options={"num_predict": 500}
        )

        return response["message"]["content"]