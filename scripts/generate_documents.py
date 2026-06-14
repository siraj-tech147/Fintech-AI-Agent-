import os

DOCS = {
    "apple_q3_2023.txt": """APPLE INC. — Q3 2023 EARNINGS REPORT

Executive Summary
Apple Inc. reported third-quarter fiscal 2023 results with revenue of $81.8 billion, a year-over-year decline of 1.4%. Services grew strongly while hardware faced headwinds.

Revenue Breakdown by Segment
- iPhone: $39.7 billion (-2.4% YoY)
- Mac: $6.8 billion (-7.3% YoY)
- iPad: $5.8 billion (+19.9% YoY)
- Wearables, Home and Accessories: $8.3 billion (-2.5% YoY)
- Services: $21.2 billion (+8.2% YoY)

Total Hardware Revenue: $60.6 billion
Total Services Revenue: $21.2 billion

Supply Chain and Operational Risks
The company continues to navigate significant supply chain risks. Geopolitical tensions between the United States and China pose material risks to manufacturing operations. Approximately 90% of Apple products are assembled in China, creating concentration risk that management is actively working to mitigate through diversification into India and Vietnam.

Component shortages in advanced semiconductors required significant engineering and procurement coordination. Lead times from TSMC for 3nm process nodes remain extended. The ongoing conflict between Russia and Ukraine has disrupted neon gas supply chains critical to semiconductor lithography, adding cost pressure to production.

Gross Margin
Gross margin was 44.5%, compared to 43.3% in the prior year quarter. Product gross margin was 35.4% while Services gross margin reached 70.5%.

Capital Allocation
Apple returned over $24 billion to shareholders during the quarter, including $3.8 billion in dividends and $20.5 billion through share repurchases.
""",

    "microsoft_annual_2023.txt": """MICROSOFT CORPORATION — FISCAL YEAR 2023 ANNUAL REPORT

Financial Highlights
Microsoft delivered record fiscal year 2023 results with total revenue of $211.9 billion, an increase of 7% year-over-year. Operating income reached $88.5 billion and net income was $72.4 billion.

Segment Performance
Productivity and Business Processes: $69.3 billion (+9% YoY)
Intelligent Cloud: $87.9 billion (+19% YoY)
  - Azure grew 29% year-over-year
More Personal Computing: $54.7 billion (-9% YoY)

Cloud and AI Strategy
Microsoft has made substantial investments in artificial intelligence through its partnership with OpenAI. Azure AI services revenue grew over 100% year-over-year. The company committed $13 billion in OpenAI investment.

Research and Development
Microsoft invested $27.2 billion in research and development. Key investment areas include generative AI, quantum computing, and cloud infrastructure with $50 billion in planned capital expenditures.
""",

    "amazon_q2_2023.txt": """AMAZON.COM INC. — Q2 2023 EARNINGS REPORT

Second Quarter Results
Amazon reported net sales of $134.4 billion for Q2 2023, an increase of 11% year-over-year. Operating income increased to $7.7 billion from $3.3 billion in Q2 2022.

Segment Results
North America: $82.5 billion net sales, operating income $3.2 billion
International: $29.7 billion net sales, operating loss $(0.9) billion
Amazon Web Services AWS: $22.1 billion net sales (+12% YoY), operating income $5.4 billion

AWS Performance and AI Strategy
AWS revenue growth of 12% reflected modest deceleration as enterprises optimized cloud spending. Amazon announced a $4 billion investment in Anthropic to secure access to advanced AI models. Amazon launched Amazon Bedrock for building AI applications.

Advertising Revenue
Advertising services revenue reached $10.7 billion, growing 22% year-over-year.
""",

    "nvidia_q1_2024.txt": """NVIDIA CORPORATION — Q1 FY2024 EARNINGS REPORT

Record Results
NVIDIA reported quarterly revenue of $7.19 billion for Q1 FY2024. Data Center revenue was $4.28 billion growing 55% year-over-year driven by unprecedented demand for AI accelerators.

Revenue by Platform
Data Center: $4.28 billion (+55% YoY)
Gaming: $2.24 billion (+11% QoQ)
Professional Visualization: $295 million
Automotive: $296 million

Demand for H100 GPUs
NVIDIA H100 Tensor Core GPUs became the defining product of the generative AI boom. Lead times for H100 clusters extended to 6-12 months as hyperscalers including Microsoft, Google, Amazon, and Meta placed multi-billion dollar orders. H100 GPU pricing ranges between $25,000 and $40,000 per unit.

Supply Chain
NVIDIA relies on TSMC for manufacturing using 4nm and 5nm process nodes. CoWoS packaging capacity at TSMC remains a bottleneck constraining H100 production volumes. HBM3 memory supply from SK Hynix, Samsung, and Micron also represents a significant constraint.

Geopolitical Risk
US export controls restricting sale of advanced AI chips to China represent a material revenue risk.
""",

    "tesla_q3_2023.txt": """TESLA INC. — Q3 2023 EARNINGS REPORT

Quarterly Results
Tesla delivered 435,059 vehicles in Q3 2023, representing growth of 27% year-over-year. Total revenue reached $23.4 billion. Automotive revenue was $19.6 billion. Energy Generation and Storage revenue reached $1.6 billion.

Profitability
GAAP operating income was $1.76 billion with an operating margin of 7.6%, down from 17.2% in Q3 2022. The decline reflected deliberate price reductions across all vehicle models to prioritize volume growth.

Energy Business
The Energy division reported record quarterly revenues driven by Megapack utility-scale battery storage deployments. Tesla energy storage deployments grew 90% year-over-year to 4.0 GWh.

Supply Chain
Lithium and battery raw material costs stabilized during the quarter. The transition to LFP Lithium Iron Phosphate chemistry for standard-range vehicles continues, reducing dependence on nickel and cobalt.
""",

    "meta_q2_2023.txt": """META PLATFORMS INC. — Q2 2023 EARNINGS REPORT

Revenue Recovery
Meta Platforms reported Q2 2023 revenue of $32.0 billion, representing growth of 11% year-over-year. Advertising revenue was $31.5 billion.

Family of Apps Performance
Daily Active People across Meta Family of Apps reached 3.07 billion, growing 7% year-over-year.

Segment Results
Family of Apps: Revenue $31.9 billion, operating income $13.1 billion with 41% margin
Reality Labs: Revenue $276 million, operating loss $(3.74) billion

Cost Efficiency
Meta Year of Efficiency initiative resulted in headcount reduction from approximately 87,000 to 71,500 employees. Total expenses declined 11% year-over-year.

Threads Launch
Meta launched Threads achieving 100 million user sign-ups in five days, the fastest consumer internet product growth in history.
""",

    "google_q3_2023.txt": """ALPHABET INC. GOOGLE — Q3 2023 EARNINGS REPORT

Financial Summary
Alphabet reported Q3 2023 revenues of $76.7 billion, an increase of 11% year-over-year. Net income was $19.7 billion, up 42% year-over-year. Operating margin expanded to 28% from 25% in Q3 2022.

Revenue by Segment
Google Search and Other: $44.0 billion (+11% YoY)
YouTube Ads: $7.95 billion (+12% YoY)
Google Cloud: $8.41 billion (+22% YoY), first profitable quarter with operating income $266 million

Google Cloud Milestone
Google Cloud achieved its first-ever positive operating income. Cloud revenue grew 22% year-over-year driven by AI-related workloads. Google partnership with Anthropic provides access to leading AI safety research.

Regulatory Environment
Alphabet faced material regulatory risk from the US Department of Justice antitrust trial challenging Google agreements to be the default search engine on Apple devices.
""",

    "jpmorgan_annual_2023.txt": """JPMORGAN CHASE AND CO. — FISCAL YEAR 2023 ANNUAL REPORT

Record Performance
JPMorgan Chase reported record full-year 2023 net income of $49.6 billion, or $16.23 diluted EPS, representing growth of 32% year-over-year. Net revenue reached $177.6 billion.

Revenue by Business
Consumer and Community Banking: $69.9 billion (+33% YoY)
Commercial Banking: $17.4 billion (+49% YoY)
Corporate and Investment Bank: $51.5 billion (+3% YoY)
Asset and Wealth Management: $18.7 billion (+8% YoY)

First Republic Acquisition
JPMorgan acquired First Republic Bank in May 2023 following government seizure, adding approximately $200 billion in loans and $90 billion in deposits.

Technology and AI Investment
The company invested $15.3 billion in technology in 2023, employing over 60,000 technologists. AI initiatives include fraud detection, risk management, and customer service automation.
""",

    "supply_chain_risk_report_2023.txt": """GLOBAL SUPPLY CHAIN RISK ASSESSMENT REPORT — Q4 2023

Executive Summary
This report analyzes systemic supply chain risks facing Fortune 500 companies across manufacturing, technology, and retail sectors during 2023.

Geopolitical Risk Factors

China Taiwan Tensions
The risk of military conflict relating to Taiwan represents the single highest-impact supply chain risk for technology manufacturers. Taiwan produces approximately 60% of global semiconductor output, including 90% of the most advanced chips. TSMC alone accounts for 54% of global foundry revenue. A disruption to Taiwanese semiconductor production would cause production halts across automotive, consumer electronics, and medical devices within 90 days.

Russia Ukraine Conflict Impact
The ongoing conflict disrupted global supplies of neon gas critical for semiconductor lasers, titanium for aerospace components, and palladium for automotive catalytic converters. Ukraine and Russia collectively supplied 45-50% of global neon production.

Red Sea Shipping Disruptions
Houthi militant attacks on commercial vessels in the Red Sea forced shipping companies to reroute around Africa Cape of Good Hope. This added 10-14 days to Asia-Europe transit times and increased shipping costs by 150-200%.

Panama Canal Drought
Panama Canal water levels fell to critically low levels due to drought, restricting daily vessel transits from 36-38 to 22-24 ships. Panama Canal accounts for roughly 5% of global maritime trade.

Recommendations
1. Dual-source critical components where technically feasible
2. Build strategic inventory buffers of 90-120 days for highest-risk components
3. Develop comprehensive supplier mapping to tier 3 and beyond
4. Implement scenario planning for Taiwan conflict and prolonged Red Sea disruption
""",

    "tech_sector_outlook_2024.txt": """TECHNOLOGY SECTOR INVESTMENT OUTLOOK — 2024

Market Overview
The technology sector enters 2024 with momentum from artificial intelligence enthusiasm. The NASDAQ Composite gained 43% in 2023 driven primarily by the Magnificent Seven stocks which collectively added over $5 trillion in market capitalization.

Generative AI Analysis
Generative AI represents the most significant technology transition since the mobile internet shift. Enterprise adoption is accelerating across software development, customer service, content creation, and data analysis. Infrastructure layer beneficiaries including NVIDIA, TSMC, and cloud providers have captured the majority of value creation.

Cloud Computing Growth
Hyperscaler capital expenditure guidance for 2024 ranges from $35-60 billion per company driven primarily by AI infrastructure investment. Cloud market share remains concentrated with AWS approximately 32%, Azure approximately 23%, Google Cloud approximately 10%.

Semiconductor Cycle Recovery
The semiconductor industry is expected to recover from a severe inventory correction in 2024. Memory chip prices began recovering in Q4 2023 after declining 50-70% from peaks.

Key Risks
1. Interest rate persistence above 4% compressing growth stock multiples
2. AI spending moderation if enterprise ROI does not materialize
3. Escalation of US-China technology conflict expanding export controls
4. Regulatory actions disrupting business models of platform companies
"""
}

os.makedirs("data/raw", exist_ok=True)

for filename, content in DOCS.items():
    filepath = os.path.join("data", "raw", filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Created: {filepath}")

print(f"\nDone. Created {len(DOCS)} documents.")