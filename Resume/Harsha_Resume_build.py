import sys

from reportlab.lib.colors import Color, HexColor
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

FONT_DIR = "/System/Library/Fonts/Supplemental/"
pdfmetrics.registerFont(TTFont("TNR", FONT_DIR + "Times New Roman.ttf"))
pdfmetrics.registerFont(TTFont("TNR-B", FONT_DIR + "Times New Roman Bold.ttf"))
pdfmetrics.registerFont(TTFont("TNR-I", FONT_DIR + "Times New Roman Italic.ttf"))
pdfmetrics.registerFont(TTFont("TNR-BI", FONT_DIR + "Times New Roman Bold Italic.ttf"))
pdfmetrics.registerFont(TTFont("Arial-B", FONT_DIR + "Arial Bold.ttf"))
pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")

NAVY = HexColor("#1A1A2E")
SKILL = HexColor("#1F2937")
RULE = Color(0.122, 0.306, 0.475)

OUT = sys.argv[1] if len(sys.argv) > 1 else "Harsha_Resume_AI_Engineer.pdf"
SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0

BODY = 10.5 * SCALE
LEAD = 14 * SCALE  # roomier line height for readability

name_style = ParagraphStyle(
    "name", fontName="Arial-B", fontSize=20, leading=24, alignment=TA_CENTER, textColor=NAVY, spaceAfter=4,
)
LINK = HexColor("#0563C1")
contact_style = ParagraphStyle("contact", fontName="TNR", fontSize=10, leading=14, alignment=TA_CENTER, spaceAfter=2)
section_style = ParagraphStyle(
    "section", fontName="TNR-B", fontSize=11.5, leading=15, spaceBefore=12 * SCALE, spaceAfter=2,
)
body_style = ParagraphStyle(
    "body", fontName="TNR", fontSize=BODY, leading=LEAD, alignment=TA_JUSTIFY, spaceAfter=4,
)
skill_style = ParagraphStyle(
    "skill", fontName="TNR", fontSize=BODY, leading=LEAD, textColor=SKILL,
    leftIndent=0, alignment=TA_JUSTIFY, spaceAfter=5 * SCALE,
)
bullet_style = ParagraphStyle(
    "bullet", fontName="TNR", fontSize=BODY, leading=LEAD, textColor=NAVY, alignment=TA_JUSTIFY,
    leftIndent=20, bulletIndent=4, bulletFontName="TNR", bulletFontSize=BODY,
    spaceBefore=1, spaceAfter=5 * SCALE,
)
role_left = ParagraphStyle("role_l", fontName="TNR-B", fontSize=11, leading=14)
role_right = ParagraphStyle("role_r", fontName="TNR-I", fontSize=9.5, leading=14, alignment=TA_RIGHT)
project_style = ParagraphStyle("project", fontName="TNR-I", fontSize=BODY, leading=LEAD, spaceBefore=2, spaceAfter=4)

story = []


def section(title):
    story.append(Paragraph(title, section_style))
    story.append(HRFlowable(width="100%", thickness=1, color=RULE, spaceBefore=2, spaceAfter=8))


def role(org, title, where_when, project=None):
    t = Table(
        [[Paragraph(f"{org} | <i><font name='TNR-I'>{title}</font></i>", role_left), Paragraph(where_when, role_right)]],
        colWidths=["62%", "38%"],
    )
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 10 * SCALE), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
    ]))
    story.append(t)
    if project:
        story.append(Paragraph(project, project_style))


def bullets(items):
    for it in items:
        story.append(Paragraph(it, bullet_style, bulletText="\u2022"))


story.append(Paragraph("MANO HARSHA DAVULURI", name_style))
story.append(Spacer(1, 6))
LINKEDIN_URL = "https://www.linkedin.com/in/mano-harsha-davuluri"
li_link = f'<a href="{LINKEDIN_URL}" color="{LINK.hexval()}">linkedin.com/in/mano-harsha-davuluri</a>'
story.append(Paragraph(
    f"+91 9390003039 | manoharsha44@gmail.com | {li_link} | Bengaluru, India",
    contact_style,
))
story.append(Spacer(1, 4))

section("PROFESSIONAL SUMMARY")
story.append(Paragraph(
    "Results-driven <b>NITian</b> and <b>AI &amp; Data Engineer</b> with 3+ years of experience building production "
    "Generative AI applications and scalable data platforms. Specializes in agentic AI (MCP, LLM tool-calling, RAG "
    "with vector search), LLMOps with MLflow, and FastAPI services on Databricks, with a strong foundation in Spark, "
    "AWS, data lakes, and ETL pipelines. Architected and launched an enterprise conversational AI assistant that "
    "enables natural-language data discovery across data assets, products, and domains. Proven track record of "
    "leading cross-functional teams and driving AI-led innovation with data governance at enterprise scale.",
    body_style,
))

section("TECHNICAL SKILLS")
skills = [
    ("Generative AI &amp; Agents",
     "Agentic AI, Multi-agent Systems (Agent-to-Agent), Retrieval-Augmented Generation (RAG), GraphRAG, MCP (FastMCP), "
     "LangChain, LangGraph, OpenAI API, LLMs (Anthropic Claude, Meta Llama), Prompt Engineering, "
     "Guardrails, Embeddings, Vector Database (Databricks Vector Search), Hybrid Search (pgvector HNSW, RRF), Machine Learning."),
    ("LLMOps &amp; AI Platforms",
     "MLflow 3 (Tracing, LLM Judges), Model Serving, AI Gateway (Routing, Fallbacks), Databricks Apps, "
     "AI Tools (Claude Code, Cursor)."),
    ("Cloud, Platforms &amp; Databases",
     "Databricks (Unity Catalog, Lakebase, Delta Lake, SQL Warehouses), AWS (Bedrock, S3, Lambda, API Gateway, ECR, EKS/Kubernetes, CloudWatch), "
     "PostgreSQL."),
    ("Data Engineering",
     "Apache Spark, PySpark, Spark SQL, Delta Lake, Brickflow, SparkExpectations, DBT, Informatica CDGC."),
    ("Data Modeling",
     "Dimensional Modeling, Star/Snowflake Schema, SCD Type 1/2, Medallion, Lakehouse, Data Governance."),
    ("Programming &amp; DevOps",
     "Python, SQL, FastAPI Microservices, Pydantic, Git, Docker, Jenkins CI/CD, OAuth 2.0 (Okta, M2M)."),
]
for label, value in skills:
    story.append(Paragraph(f"<b>{label}:</b> {value}", skill_style))

section("PROFESSIONAL EXPERIENCE")
role("NIKE", "Software Engineer II \u2013 AI", "Bengaluru, India | Jan 2026 \u2013 Present",
     project="Compass AI \u2013 Agentic chatbot for Nike\u2019s enterprise metadata catalog")
bullets([
    "Developed an <b>MCP (Model Context Protocol)</b> server on Databricks Apps for a <b>LangChain AI agent harness</b> "
    "powered by <b>Claude Sonnet 4.5 (Anthropic)</b>, growing it to <b>12 LLM-callable tools</b>, incl. a <b>multi-agent</b> "
    "(agent-to-agent) tool calling Nike\u2019s AirTalk chatbot on the user\u2019s behalf via <b>Okta OAuth</b>, and tools "
    "for AI-proposed data products, docs lookup, and catalog stats.",
    "Created retrieval tools over <b>Lakebase (Postgres)</b> with <b>hybrid semantic search</b> (pgvector + "
    "full-text via <b>Reciprocal Rank Fusion</b>) and safe SQL access; replaced an external REST API with direct "
    "table queries, removing a network hop and its auth.",
    "Instrumented end-to-end <b>observability</b> with <b>MLflow 3 tracing</b>, propagating request/session IDs from FastAPI to the MCP server "
    "via HTTP headers to group each multi-turn chat into one session, scored by <b>LLM-as-a-judge</b> evaluators "
    "(completeness, role adherence, tool-call efficiency, user frustration) with time-to-first-token monitoring.",
    "Configured <b>Databricks AI Gateway</b> with weighted <b>traffic splitting</b> (70% Claude Sonnet 4.6, 30% Claude "
    "Opus 5.5) and session-sticky routing, plus an automatic <b>fallback</b> to Llama 3.3 70B for high availability; "
    "added Anthropic <b>prompt caching</b> to cut token cost and latency.",
    "Crafted the agent\u2019s <b>system prompt and guardrails</b>: scope restriction to Nike metadata, "
    "non-disclosure of internals, correct bot identity, and accurate deep links to products, assets, and metrics.",
    "Productionized the MCP server across <b>dev/QA/prod</b> with <b>Jenkins CI/CD</b>, per-env config, "
    "<b>service-principal OAuth M2M</b>, and Cerberus secrets; retired a legacy MCP server and scheduled "
    "access-scope and vector index refresh jobs.",
    "Shipped <b>FastAPI</b> chatbot features: chat-history APIs (sessions, timestamped recent queries, per-session "
    "limits), a live health endpoint for UI \u201cOnline\u201d status, and resilient ServiceNow ticketing, at a "
    "<b>90% test coverage</b> gate.",
])

role("EPSILON (Publicis Groupe)", "Software Engineer I \u2013 Data &amp; ML", "Bengaluru, India | Aug 2023 \u2013 Dec 2025")
bullets([
    "Designed and implemented comprehensive <b>Data Quality</b> framework for <b>Prospect</b> project, incorporating "
    "automated discrepancy detection and real-time alerting mechanisms to ensure data integrity and compliance.",
    "Constructed scalable <b>ETL/ELT</b> data solutions processing <b>150+ billion records daily</b> into data lakes "
    "and warehouses using <b>Spark</b>; developed ML models enhancing decision-making and resulting in a "
    "<b>25% boost in quarterly revenue</b>.",
    "Optimized and tuned Spark jobs for large-scale datasets (<b>30+ TB</b>), implementing performance best practices "
    "and reducing infrastructure costs by <b>46%</b>.",
    "Collaborated with cross-functional teams to establish data governance standards and implement "
    "<b>CI/CD pipelines</b> for automated data processing workflows.",
    "Built end-to-end data pipelines encompassing ingestion, ETL, data archiving, warehousing, and reporting "
    "automation using <b>Apache Spark</b> on <b>Databricks Delta</b> tables.",
    "Collaborated with solution architects and business stakeholders to design and implement complex ML models for "
    "predictive analytics and BI solutions.",
])

section("CERTIFICATIONS")
bullets([
    "Databricks Certified Generative AI Engineer Associate \u2013 Databricks (Issued 2026)",
    "Databricks Certified Data Engineer Associate \u2013 Databricks (Issued 2024)",
])

section("EDUCATION")
story.append(Paragraph(
    "National Institute of Technology (NIT) Karnataka <font name='TNR-I' size='9.5'>| Aug 2019 - May 2023</font>",
    role_left,
))
story.append(Spacer(1, 4))
story.append(Paragraph("Bachelor of Technology | Surathkal, Karnataka", body_style))

doc = SimpleDocTemplate(
    OUT, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=36, bottomMargin=36,
    title="Mano Harsha Davuluri - Resume", author="Mano Harsha Davuluri",
)
doc.build(story)

from pypdf import PdfReader
print("pages:", len(PdfReader(OUT).pages))
