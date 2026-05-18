from io import BytesIO

import streamlit as st

from src.schemas.blog import BlogData
from src.services.blog_service import BlogGenerationService


st.set_page_config(
    page_title="BlogAgentic Studio",
    page_icon="B",
    layout="wide",
    initial_sidebar_state="collapsed",
)


@st.cache_resource
def get_service() -> BlogGenerationService:
    return BlogGenerationService()


def ensure_state() -> None:
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "Light"
    if "session_history" not in st.session_state:
        st.session_state["session_history"] = []
    if "latest_blog" not in st.session_state:
        st.session_state["latest_blog"] = None
    if "generation_steps" not in st.session_state:
        st.session_state["generation_steps"] = []


def get_tokens(theme: str) -> dict[str, str]:
    dark = theme == "Dark"
    return {
        "bg": "#0e0e10" if dark else "#f5f4ef",
        "surface": "#151518" if dark else "#fffdfa",
        "surface_soft": "#111214" if dark else "#f0eee7",
        "canvas": "#101113" if dark else "#fffefb",
        "text": "#f5f3ec" if dark else "#111111",
        "muted": "#aaa69a" if dark else "#666055",
        "line": "rgba(255,255,255,0.10)" if dark else "rgba(17,17,17,0.10)",
        "button": "#f3f1ea" if dark else "#111111",
        "button_text": "#111111" if dark else "#f7f4ec",
        "input_bg": "#111214" if dark else "#fbfaf6",
        "shadow": "0 24px 50px rgba(0,0,0,0.28)" if dark else "0 18px 40px rgba(0,0,0,0.06)",
    }


def inject_styles(theme: str) -> None:
    t = get_tokens(theme)
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700&display=swap');

        :root {{
            --bg: {t["bg"]};
            --surface: {t["surface"]};
            --surface-soft: {t["surface_soft"]};
            --canvas: {t["canvas"]};
            --text: {t["text"]};
            --muted: {t["muted"]};
            --line: {t["line"]};
            --button: {t["button"]};
            --button-text: {t["button_text"]};
            --input-bg: {t["input_bg"]};
            --shadow: {t["shadow"]};
        }}

        .stApp {{
            background: var(--bg);
            color: var(--text);
        }}

        html, body, [class*="css"] {{
            font-family: 'Manrope', sans-serif;
            color: var(--text);
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        [data-testid="stMainBlockContainer"] {{
            max-width: 1320px;
            padding-top: 1.4rem;
            padding-bottom: 2rem;
        }}

        h1, h2, h3 {{
            color: var(--text);
            letter-spacing: 0;
        }}

        .studio-topbar {{
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 1rem;
            margin-bottom: 1.25rem;
        }}

        .studio-tag {{
            font-size: 0.78rem;
            font-weight: 800;
            color: var(--muted);
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.3rem;
        }}

        .studio-title {{
            font-family: 'Source Serif 4', serif;
            font-size: 2.3rem;
            line-height: 1;
            margin: 0;
        }}

        .studio-copy {{
            color: var(--muted);
            font-size: 0.95rem;
            line-height: 1.6;
            margin-top: 0.5rem;
            max-width: 44rem;
        }}

        .rail, .history-shell {{
            background: var(--surface);
            border: 1px solid var(--line);
            border-radius: 14px;
            box-shadow: var(--shadow);
        }}

        .rail {{
            padding: 1.15rem;
        }}

        .history-shell {{
            padding: 1rem;
        }}

        .rail-title, .history-title {{
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: var(--muted);
            font-weight: 800;
            margin-bottom: 0.8rem;
        }}

        .canvas-shell {{
            background: var(--canvas);
            border: 1px solid var(--line);
            border-radius: 18px;
            box-shadow: var(--shadow);
            padding: 0;
            overflow: hidden;
        }}

        .canvas-header {{
            padding: 1.15rem 1.35rem;
            border-bottom: 1px solid var(--line);
            background: var(--surface);
        }}

        .canvas-kicker {{
            color: var(--muted);
            font-size: 0.76rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            font-weight: 800;
        }}

        .canvas-doc {{
            padding: 2rem 2.6rem 2.4rem 2.6rem;
            max-width: 780px;
            margin: 0 auto;
            background: var(--canvas);
        }}

        .doc-title {{
            font-family: 'Source Serif 4', serif;
            font-size: 3rem;
            line-height: 1.02;
            margin: 0.45rem 0 0.8rem 0;
        }}

        .doc-meta {{
            color: var(--muted);
            font-size: 0.9rem;
            margin-bottom: 1.4rem;
        }}

        .status-shell {{
            margin-top: 1rem;
            background: var(--surface-soft);
            border: 1px solid var(--line);
            border-radius: 12px;
            padding: 0.9rem 1rem;
        }}

        .status-step {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.22rem 0;
            font-size: 0.9rem;
        }}

        .status-dot {{
            width: 0.42rem;
            height: 0.42rem;
            border-radius: 999px;
            background: var(--text);
            flex: 0 0 auto;
        }}

        .history-item {{
            padding: 0.85rem 0;
            border-bottom: 1px solid var(--line);
        }}

        .history-item:last-child {{
            border-bottom: 0;
            padding-bottom: 0;
        }}

        .history-name {{
            font-size: 0.96rem;
            font-weight: 800;
            margin-bottom: 0.14rem;
        }}

        .history-meta {{
            font-size: 0.81rem;
            color: var(--muted);
        }}

        .export-label {{
            font-size: 0.8rem;
            font-weight: 800;
            color: var(--muted);
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin: 0.4rem 0 0.8rem 0;
        }}

        .stTextInput input {{
            background: var(--input-bg) !important;
            color: var(--text) !important;
            border: 1px solid var(--line) !important;
            border-radius: 10px !important;
            min-height: 2.8rem;
        }}

        .stSelectbox [data-baseweb="select"] > div {{
            background: var(--input-bg) !important;
            color: var(--text) !important;
            border: 1px solid var(--line) !important;
            border-radius: 10px !important;
            min-height: 2.8rem;
        }}

        .stSelectbox span {{
            color: var(--text) !important;
        }}

        .stTextInput label, .stSelectbox label, .stSegmentedControl label {{
            color: var(--text) !important;
        }}

        .stButton > button {{
            background: var(--button) !important;
            color: var(--button-text) !important;
            border: 1px solid var(--line) !important;
            border-radius: 10px !important;
            min-height: 2.8rem;
            font-weight: 700 !important;
        }}

        .stDownloadButton > button {{
            background: var(--surface) !important;
            color: var(--text) !important;
            border: 1px solid var(--line) !important;
            border-radius: 10px !important;
            min-height: 2.8rem;
        }}

        .stMarkdown, .stCaption, div[data-testid="stMarkdownContainer"] p {{
            color: inherit;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def has_docx_support() -> bool:
    try:
        from docx import Document  # noqa: F401
        return True
    except ImportError:
        return False


def has_pdf_support() -> bool:
    try:
        from reportlab.lib.pagesizes import A4  # noqa: F401
        from reportlab.pdfgen import canvas  # noqa: F401
        return True
    except ImportError:
        return False


def build_markdown_bytes(blog: BlogData) -> bytes:
    return f"# {blog.title}\n\n{blog.content}".encode("utf-8")


def build_docx_bytes(blog: BlogData) -> bytes:
    from docx import Document

    document = Document()
    document.add_heading(blog.title, level=0)
    document.add_paragraph(
        f"{blog.topic} | {blog.language} | {blog.tone} tone | {blog.reading_time_minutes} min read"
    )
    for block in blog.content.split("\n\n"):
        cleaned = block.strip()
        if not cleaned:
            continue
        if cleaned.startswith("#"):
            document.add_heading(cleaned.lstrip("# ").strip(), level=1)
        else:
            document.add_paragraph(cleaned)
    buffer = BytesIO()
    document.save(buffer)
    buffer.seek(0)
    return buffer.read()


def _draw_wrapped_line(pdf, text: str, x: float, y: float, max_width: float) -> float:
    from reportlab.pdfbase.pdfmetrics import stringWidth

    words = text.split()
    current_line: list[str] = []
    for word in words:
        candidate = " ".join(current_line + [word])
        if stringWidth(candidate, "Helvetica", 11) <= max_width:
            current_line.append(word)
            continue
        pdf.drawString(x, y, " ".join(current_line))
        y -= 16
        current_line = [word]
    if current_line:
        pdf.drawString(x, y, " ".join(current_line))
        y -= 16
    return y


def build_pdf_bytes(blog: BlogData) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.pdfgen import canvas

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    x_margin = 0.85 * inch
    y = height - 0.9 * inch
    usable_width = width - (2 * x_margin)

    pdf.setTitle(blog.title)
    pdf.setFont("Helvetica-Bold", 18)
    y = _draw_wrapped_line(pdf, blog.title, x_margin, y, usable_width)
    pdf.setFont("Helvetica", 10)
    y -= 4
    y = _draw_wrapped_line(
        pdf,
        f"{blog.topic} | {blog.language} | {blog.tone} tone | {blog.reading_time_minutes} min read",
        x_margin,
        y,
        usable_width,
    )
    y -= 8
    pdf.setFont("Helvetica", 11)

    for raw_line in blog.content.splitlines():
        line = raw_line.strip()
        if not line:
            y -= 8
        elif line.startswith("#"):
            if y < 80:
                pdf.showPage()
                y = height - 0.9 * inch
            pdf.setFont("Helvetica-Bold", 13)
            y = _draw_wrapped_line(pdf, line.lstrip("# ").strip(), x_margin, y, usable_width)
            pdf.setFont("Helvetica", 11)
        else:
            if y < 80:
                pdf.showPage()
                y = height - 0.9 * inch
                pdf.setFont("Helvetica", 11)
            y = _draw_wrapped_line(pdf, line, x_margin, y, usable_width)

        if y < 80:
            pdf.showPage()
            y = height - 0.9 * inch
            pdf.setFont("Helvetica", 11)

    pdf.save()
    buffer.seek(0)
    return buffer.read()


def get_history(service: BlogGenerationService, limit: int = 8) -> list[tuple[str, BlogData]]:
    db_history = service.list_history(limit).items
    session_history = st.session_state.get("session_history", [])
    combined: dict[str, BlogData] = {}
    for item in session_history:
        combined[f"session-{item.created_at.isoformat()}-{item.title}"] = item
    for item in db_history:
        combined[item.id] = item
    return list(combined.items())[:limit]


def render_history(service: BlogGenerationService) -> None:
    history = get_history(service)
    st.markdown('<div class="history-shell">', unsafe_allow_html=True)
    st.markdown('<div class="history-title">Draft History</div>', unsafe_allow_html=True)
    if not history:
        st.info("No drafts yet.")
    else:
        for item_id, item in history:
            left, right = st.columns([0.72, 0.28], gap="small")
            with left:
                st.markdown(
                    f"""
                    <div class="history-item">
                        <div class="history-name">{item.title}</div>
                        <div class="history-meta">{item.topic} | {item.language} | {item.created_at.strftime("%d %b")}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with right:
                if st.button("Open", key=f"history-{item_id}", use_container_width=True):
                    st.session_state["latest_blog"] = item
                    st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_status() -> None:
    steps = st.session_state.get("generation_steps", [])
    if not steps:
        return
    body = "".join(
        f'<div class="status-step"><span class="status-dot"></span><span>{step}</span></div>'
        for step in steps
    )
    st.markdown(f'<div class="status-shell">{body}</div>', unsafe_allow_html=True)


def render_preview(blog: BlogData) -> None:
    st.markdown(
        f"""
        <div class="canvas-shell">
            <div class="canvas-header">
                <div class="canvas-kicker">Document Preview</div>
            </div>
            <div class="canvas-doc">
                <div class="doc-title">{blog.title}</div>
                <div class="doc-meta">{blog.topic} | {blog.language} | {blog.tone} tone | {blog.reading_time_minutes} min read</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(blog.content)
    st.markdown("</div></div>", unsafe_allow_html=True)

    st.markdown('<div class="export-label">Export</div>', unsafe_allow_html=True)
    col_md, col_pdf, col_docx = st.columns(3)
    with col_md:
        st.download_button(
            "Markdown",
            data=build_markdown_bytes(blog),
            file_name="blogagentic-post.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col_pdf:
        if has_pdf_support():
            st.download_button(
                "PDF",
                data=build_pdf_bytes(blog),
                file_name="blogagentic-post.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            st.button("PDF", disabled=True, use_container_width=True)
    with col_docx:
        if has_docx_support():
            st.download_button(
                "Word",
                data=build_docx_bytes(blog),
                file_name="blogagentic-post.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )
        else:
            st.button("Word", disabled=True, use_container_width=True)


def generate_blog(service: BlogGenerationService, topic: str, language: str, tone: str, length: str) -> None:
    st.session_state["generation_steps"] = [
        "Preparing",
        "Generating title",
        "Generating article",
        "Finalizing",
    ]
    response = service.generate_blog_from_form(
        topic=topic,
        language=language,
        tone=tone,
        length=length,
    )
    st.session_state["latest_blog"] = response.data
    st.session_state["session_history"] = [
        response.data,
        *st.session_state.get("session_history", []),
    ][:10]


ensure_state()

top_left, top_right = st.columns([0.8, 0.2], gap="small")
with top_right:
    chosen_theme = st.segmented_control(
        "Theme",
        options=["Light", "Dark"],
        default=st.session_state["theme_mode"],
        key="theme_toggle",
    )
    if chosen_theme:
        st.session_state["theme_mode"] = chosen_theme

theme = st.session_state["theme_mode"]
inject_styles(theme)
service = get_service()

with top_left:
    st.markdown(
        """
        <section class="studio-topbar">
            <div>
                <div class="studio-tag">BlogAgentic Studio</div>
                <h1 class="studio-title">Writing Studio</h1>
                <div class="studio-copy">A focused workspace for generating, revisiting, and exporting polished blog drafts.</div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

left_col, right_col = st.columns([0.92, 2.08], gap="large")

with left_col:
    st.markdown('<div class="rail">', unsafe_allow_html=True)
    st.markdown('<div class="rail-title">Compose</div>', unsafe_allow_html=True)
    with st.form("generate_blog_form", clear_on_submit=False):
        topic = st.text_input("Topic", placeholder="Agentic AI workflows for startups")
        language = st.selectbox("Language", ["English", "Hindi", "French", "Spanish", "German"])
        tone = st.selectbox("Tone", ["Professional", "Thought Leadership", "Conversational", "Technical"])
        length = st.selectbox("Length", ["short", "medium", "long"], index=1)
        submitted = st.form_submit_button("Generate Draft", use_container_width=True)
    render_status()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height: 1rem'></div>", unsafe_allow_html=True)
    render_history(service)

    if submitted:
        try:
            generate_blog(service, topic, language, tone, length)
        except Exception as exc:
            st.error(str(exc))
        else:
            st.rerun()

with right_col:
    if st.session_state.get("latest_blog") is not None:
        render_preview(st.session_state["latest_blog"])
    else:
        st.markdown(
            """
            <div class="canvas-shell">
                <div class="canvas-header">
                    <div class="canvas-kicker">Document Preview</div>
                </div>
                <div class="canvas-doc">
                    <div class="doc-title">Your draft will appear here.</div>
                    <div class="doc-meta">Generate a blog to open the writing canvas.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
