import gradio as gr
from researcher import Researcher
from guardrails import check_input

researcher = Researcher()
current_options = []
current_topic = ""


def get_clarifying_options(topic):
    global current_topic, current_options

    is_valid, error = check_input(topic)
    if not is_valid:
        return (
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            f"❌ {error}"
        )

    current_topic = topic
    current_options = researcher.generate_clarifying_options(topic)

    return (
        gr.update(choices=current_options, visible=True, value=None),
        gr.update(visible=True),
        gr.update(visible=True),
        f"✅ Topic: **{topic}**\n\nSelect a research angle or type your own:"
    )


def analyzing_start(topic):
    if not topic or len(topic.strip()) < 3:
        return "❌ Please enter a valid topic."
    return "⏳ Analyzing topic and generating research angles..."


def run_research(selected_option, custom_option):
    global current_topic

    angle = custom_option if custom_option else selected_option

    if not angle:
        return "❌ Please select or enter a research angle."

    is_valid, error = check_input(angle)
    if not is_valid:
        return f"❌ {error}"

    report, session_id = researcher.research(current_topic, angle)

    return f"## Research Complete ✅\n\n**Topic:** {current_topic}\n**Angle:** {angle}\n\n---\n\n{report}"


def researching_start(selected_option, custom_option):
    angle = custom_option if custom_option else selected_option
    if not angle:
        return "❌ Please select or enter a research angle."
    return f"⏳ Researching: *{angle}*\n\nThis takes 30-60 seconds. Please wait..."


def answer_question(question):
    is_valid, error = check_input(question)
    if not is_valid:
        return f"❌ {error}"
    return researcher.answer_question(question)


def answering_start(question):
    if not question:
        return "❌ Please enter a question."
    return "⏳ Searching knowledge base..."


def get_topics():
    topics = researcher.kb.get_topics()
    if not topics:
        return "No research sessions yet. Research a topic first."
    return "**Researched Topics:**\n" + "\n".join([f"- {t}" for t in topics])


with gr.Blocks(title="ARIA — Autonomous Research Intelligence Assistant") as demo:

    gr.Markdown("""
    # ARIA
    ### Autonomous Research & Intelligence Assistant
    *Fully local. Zero cloud. Your data stays on your machine.*
    """)

    with gr.Tabs():

        with gr.Tab("🔍 Research"):
            gr.Markdown("### Step 1 — Enter your research topic")

            topic_input = gr.Textbox(
                placeholder="e.g. quantum computing, climate change, blockchain...",
                label="Research Topic",
                lines=1
            )

            analyze_btn = gr.Button("Analyze Topic →", variant="primary")

            status_text = gr.Markdown()

            gr.Markdown("### Step 2 — Choose your research angle")

            options_radio = gr.Radio(
                choices=[],
                label="Select a research angle",
                visible=False
            )

            custom_input = gr.Textbox(
                placeholder="Or type your own angle here...",
                label="Custom angle (optional)",
                visible=False
            )

            research_btn = gr.Button(
                "Start Research →",
                variant="primary",
                visible=False
            )

            gr.Markdown("### Research Report")

            report_output = gr.Markdown()

            analyze_btn.click(
                fn=analyzing_start,
                inputs=[topic_input],
                outputs=[status_text]
            ).then(
                fn=get_clarifying_options,
                inputs=[topic_input],
                outputs=[options_radio, custom_input, research_btn, status_text]
            )

            research_btn.click(
                fn=researching_start,
                inputs=[options_radio, custom_input],
                outputs=[report_output]
            ).then(
                fn=run_research,
                inputs=[options_radio, custom_input],
                outputs=[report_output]
            )

        with gr.Tab("💬 Query Knowledge Base"):
            gr.Markdown("### Ask questions about your research")
            gr.Markdown("*ARIA will answer from everything it has researched so far.*")

            topics_display = gr.Markdown()

            refresh_btn = gr.Button("Show Researched Topics")

            question_input = gr.Textbox(
                placeholder="What would you like to know?",
                label="Your Question",
                lines=2
            )

            ask_btn = gr.Button("Ask ARIA →", variant="primary")

            answer_output = gr.Markdown()

            refresh_btn.click(
                fn=get_topics,
                outputs=[topics_display]
            )

            ask_btn.click(
                fn=answering_start,
                inputs=[question_input],
                outputs=[answer_output]
            ).then(
                fn=answer_question,
                inputs=[question_input],
                outputs=[answer_output]
            )

if __name__ == "__main__":
    demo.launch()