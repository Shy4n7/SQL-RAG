import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf(filename="SQL_RAG_API_Pricing_Report.pdf"):
    pdf_path = os.path.abspath(filename)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=24,
        leftMargin=24,
        topMargin=24,
        bottomMargin=24
    )

    styles = getSampleStyleSheet()
    
    # Custom Typography Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1A365D'),
        spaceAfter=2
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor('#4A5568'),
        spaceAfter=6
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor('#2B6CB0'),
        spaceBefore=6,
        spaceAfter=3
    )

    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=2
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor('#1A202C')
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=6.5,
        leading=8,
        textColor=colors.white,
        alignment=1 # Center
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=6.5,
        leading=8,
        textColor=colors.HexColor('#2D3748'),
        alignment=1 # Center
    )

    table_cell_left = ParagraphStyle(
        'TableCellLeft',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=6.5,
        leading=8,
        textColor=colors.HexColor('#2D3748')
    )

    link_style = ParagraphStyle(
        'TableLink',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=6.5,
        leading=8,
        textColor=colors.HexColor('#2B6CB0'),
        alignment=1
    )

    elements = []

    # Title & Subtitle Header
    elements.append(Paragraph("SQL RAG Chatbot - LLM Provider Pricing & Cost Analysis", title_style))
    elements.append(Paragraph("Customized Workload Analysis: 100 - 150 Queries/Day | Exchange Rate: $1 USD = Rs. 95.74", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2B6CB0'), spaceAfter=8))

    # Section 1: Suitable Models & Estimated Monthly Cost (100 - 150 Queries/Day)
    elements.append(Paragraph("1. Suitable Model Selection & Monthly Cost (100 - 150 Queries / Day)", h2_style))
    elements.append(Paragraph("Customized estimation for SQL RAG Chatbot (~3,000 input tokens + 100 output tokens per query = 3,000 - 4,500 queries/month):", body_style))

    t1_headers = [
        Paragraph("Provider", table_header_style),
        Paragraph("Selected Model", table_header_style),
        Paragraph("Cost / Query", table_header_style),
        Paragraph("3000q/mo (100q/d)", table_header_style),
        Paragraph("4500q/mo (150q/d)", table_header_style),
        Paragraph("Best Use Fit", table_header_style),
        Paragraph("Official Pricing Link", table_header_style)
    ]

    t1_rows = [
        t1_headers,
        [Paragraph("Nex AGI", table_cell_left), Paragraph("<b>Nex-N2-Mini</b>", table_cell_left), Paragraph("Rs. 0.01 ($0.00007)", table_cell_style), Paragraph("<b>Rs. 20</b> ($0.21)", table_cell_style), Paragraph("<b>Rs. 30</b> ($0.32)", table_cell_style), Paragraph("Cost leader, MoE architecture, agentic tool-use", table_cell_left), Paragraph('<a href="https://openrouter.ai/models" color="#2B6CB0">OpenRouter Nex</a>', link_style)],
        [Paragraph("Alibaba Cloud", table_cell_left), Paragraph("<b>Qwen3.7-Flash</b>", table_cell_left), Paragraph("Rs. 0.01 ($0.00010)", table_cell_style), Paragraph("<b>Rs. 44</b> ($0.46)", table_cell_style), Paragraph("<b>Rs. 66</b> ($0.69)", table_cell_style), Paragraph("1M context window, high-throughput visual agent", table_cell_left), Paragraph('<a href="https://openrouter.ai/models" color="#2B6CB0">OpenRouter Qwen</a>', link_style)],
        [Paragraph("Cohere", table_cell_left), Paragraph("<b>Command R</b>", table_cell_left), Paragraph("Rs. 0.05 ($0.00051)", table_cell_style), Paragraph("<b>Rs. 146</b> ($1.53)", table_cell_style), Paragraph("<b>Rs. 220</b> ($2.30)", table_cell_style), Paragraph("Enterprise RAG & multi-step tool search", table_cell_left), Paragraph('<a href="https://cohere.com/pricing" color="#2B6CB0">Cohere Pricing</a>', link_style)],
        [Paragraph("OpenAI", table_cell_left), Paragraph("<b>gpt-5.6-luna</b>", table_cell_left), Paragraph("Rs. 0.07 ($0.00072)", table_cell_style), Paragraph("<b>Rs. 207</b> ($2.16)", table_cell_style), Paragraph("<b>Rs. 310</b> ($3.24)", table_cell_style), Paragraph("Flagship lightweight, 128K context, native auto prompt caching", table_cell_left), Paragraph('<a href="https://openai.com/api/pricing/" color="#2B6CB0">OpenAI Pricing</a>', link_style)],
        [Paragraph("Google", table_cell_left), Paragraph("<b>Gemini 3.1 Flash-Lite</b>", table_cell_left), Paragraph("Rs. 0.09 ($0.00090)", table_cell_style), Paragraph("<b>Rs. 258</b> ($2.70)", table_cell_style), Paragraph("<b>Rs. 388</b> ($4.05)", table_cell_style), Paragraph("Direct codebase integration, fast schema processing", table_cell_left), Paragraph('<a href="https://ai.google.dev/pricing" color="#2B6CB0">Google AI Pricing</a>', link_style)],
        [Paragraph("Groq", table_cell_left), Paragraph("<b>Llama 3.3 70B</b>", table_cell_left), Paragraph("Rs. 0.18 ($0.00185)", table_cell_style), Paragraph("<b>Rs. 531</b> ($5.55)", table_cell_style), Paragraph("<b>Rs. 797</b> ($8.32)", table_cell_style), Paragraph("Ultra-fast real-time inference (500+ t/s)", table_cell_left), Paragraph('<a href="https://groq.com/pricing/" color="#2B6CB0">Groq Pricing</a>', link_style)],
        [Paragraph("Anthropic", table_cell_left), Paragraph("<b>Claude 3.5 Haiku</b>", table_cell_left), Paragraph("Rs. 0.27 ($0.00280)", table_cell_style), Paragraph("<b>Rs. 804</b> ($8.40)", table_cell_style), Paragraph("<b>Rs. 1,206</b> ($12.60)", table_cell_style), Paragraph("Complex SQL constraints & edge-case logic", table_cell_left), Paragraph('<a href="https://www.anthropic.com/pricing" color="#2B6CB0">Anthropic Pricing</a>', link_style)]
    ]

    t1 = Table(t1_rows, colWidths=[65, 90, 75, 80, 80, 105, 69])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2B6CB0')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 2.5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#EBF8FF')),
        ('ROWBACKGROUNDS', (0,2), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')]),
    ]))
    elements.append(t1)
    elements.append(Spacer(1, 4))

    # Section 2: Scalability Matrix Across Workload Tiers
    elements.append(Paragraph("2. Full Scalability Matrix (Monthly Costs across Workload Tiers)", h2_style))
    elements.append(Paragraph("Comparative table showing scaling expenses under alternative usage intensities:", body_style))

    t2_headers = [
        Paragraph("Model Name", table_header_style),
        Paragraph("Single Query Cost", table_header_style),
        Paragraph("Low Usage<br/>(1500q/mo (50q/d))", table_header_style),
        Paragraph("Target Use Case<br/>(4500q/mo (150q/d))", table_header_style),
        Paragraph("Mid Team<br/>(15000q/mo (500q/d))", table_header_style),
        Paragraph("Heavy Enterprise<br/>(45000q/mo (1,500q/d))", table_header_style)
    ]

    t2_rows = [
        t2_headers,
        [Paragraph("Nex-N2-Mini", table_cell_left), Paragraph("Rs. 0.01", table_cell_style), Paragraph("Rs. 10 ($0.11)", table_cell_style), Paragraph("<b>Rs. 30</b> ($0.32)", table_cell_style), Paragraph("Rs. 101 ($1.05)", table_cell_style), Paragraph("Rs. 302 ($3.15)", table_cell_style)],
        [Paragraph("Qwen3.7-Flash", table_cell_left), Paragraph("Rs. 0.01", table_cell_style), Paragraph("Rs. 22 ($0.23)", table_cell_style), Paragraph("<b>Rs. 66</b> ($0.69)", table_cell_style), Paragraph("Rs. 221 ($2.30)", table_cell_style), Paragraph("Rs. 662 ($6.91)", table_cell_style)],
        [Paragraph("Command R", table_cell_left), Paragraph("Rs. 0.05", table_cell_style), Paragraph("Rs. 73 ($0.77)", table_cell_style), Paragraph("<b>Rs. 220</b> ($2.30)", table_cell_style), Paragraph("Rs. 732 ($7.65)", table_cell_style), Paragraph("Rs. 2,197 ($22.95)", table_cell_style)],
        [Paragraph("gpt-5.6-luna", table_cell_left), Paragraph("Rs. 0.07", table_cell_style), Paragraph("Rs. 103 ($1.08)", table_cell_style), Paragraph("<b>Rs. 310</b> ($3.24)", table_cell_style), Paragraph("Rs. 1,034 ($10.80)", table_cell_style), Paragraph("Rs. 3,102 ($32.40)", table_cell_style)],
        [Paragraph("Gemini 3.1 Flash-Lite", table_cell_left), Paragraph("Rs. 0.09", table_cell_style), Paragraph("Rs. 129 ($1.35)", table_cell_style), Paragraph("<b>Rs. 388</b> ($4.05)", table_cell_style), Paragraph("Rs. 1,293 ($13.50)", table_cell_style), Paragraph("Rs. 3,878 ($40.50)", table_cell_style)],
        [Paragraph("Llama 3.3 70B (Groq)", table_cell_left), Paragraph("Rs. 0.18", table_cell_style), Paragraph("Rs. 266 ($2.77)", table_cell_style), Paragraph("<b>Rs. 797</b> ($8.32)", table_cell_style), Paragraph("Rs. 2,655 ($27.72)", table_cell_style), Paragraph("Rs. 7,966 ($83.21)", table_cell_style)],
        [Paragraph("Claude 3.5 Haiku", table_cell_left), Paragraph("Rs. 0.27", table_cell_style), Paragraph("Rs. 402 ($4.20)", table_cell_style), Paragraph("<b>Rs. 1,206</b> ($12.60)", table_cell_style), Paragraph("Rs. 4,021 ($42.00)", table_cell_style), Paragraph("Rs. 12,063 ($126.00)", table_cell_style)]
    ]

    t2 = Table(t2_rows, colWidths=[114, 75, 95, 95, 95, 90])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2C5282')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 2.5),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')]),
    ]))
    elements.append(t2)
    elements.append(Spacer(1, 4))

    # Section 3: Model Trade-offs ("The Catch")
    elements.append(Paragraph("3. Strategic Model Trade-offs ('The Catch')", h2_style))
    elements.append(Paragraph("Before selecting a model, verify the following platform risks and operational trade-offs:", body_style))

    t3_headers = [
        Paragraph("Model Class", table_header_style),
        Paragraph("Key Advantages", table_header_style),
        Paragraph("The Catch / Trade-off", table_header_style)
    ]

    t3_rows = [
        t3_headers,
        [
            Paragraph("<b>Proprietary Tier</b><br/>(Gemini, OpenAI, Anthropic)", table_cell_left),
            Paragraph("&bull; Enterprise-grade SLAs & 99.9% uptime.<br/>&bull; Paid service data protection (SOC 2, ISO 27001).<br/>&bull; Infinite scaling & automatic prompt caching.", table_cell_left),
            Paragraph("&bull; Free tier data is used to train models.<br/>&bull; Requires paying a premium (Gemini Flash-Lite is 9x more expensive than Nex-N2-Mini).", table_cell_left)
        ],
        [
            Paragraph("<b>Open Weights Tier</b><br/>(Qwen, Nex AGI via OpenRouter)", table_cell_left),
            Paragraph("&bull; Absolute lowest cost (Rs. 30-82/month).", table_cell_left),
            Paragraph("&bull; Hosted by third-party aggregators with no uptime SLAs.<br/>&bull; Lacks native enterprise security audits.", table_cell_left)
        ]
    ]

    t3 = Table(t3_rows, colWidths=[120, 222, 222])
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1A365D')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
        ('PADDING', (0,0), (-1,-1), 3),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')]),
    ]))
    elements.append(t3)
    elements.append(Spacer(1, 4))

    # Footer note
    elements.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor('#E2E8F0'), spaceAfter=8))
    footer_text = "Generated for SQL RAG Chatbot | Custom Cost Assessment Report | Date: July 2026"
    elements.append(Paragraph(footer_text, ParagraphStyle('FooterStyle', parent=styles['Normal'], fontSize=8, textColor=colors.HexColor('#A0AEC0'), alignment=1)))

    doc.build(elements)
    print(f"PDF generated successfully at: {pdf_path}")
    return pdf_path

if __name__ == "__main__":
    generate_pdf()
