const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, ShadingType, ImageRun, BorderStyle, AlignmentType, PageBreak, LevelFormat,
  Header, Footer, PageNumber, convertInchesToTwip
} = require("docx");

const CHARTS = "/home/claude/project/charts";
const OUT = "/home/claude/project/reports/Retail_BI_Business_Report.docx";

function img(path, widthIn) {
  const data = fs.readFileSync(path);
  const w = widthIn * 96;
  return new ImageRun({ data, type: "png", transformation: { width: w, height: w * 0.58 } });
}
function imgExact(path, widthPx, heightPx) {
  const data = fs.readFileSync(path);
  return new ImageRun({ data, type: "png", transformation: { width: widthPx, height: heightPx } });
}

const NAVY = "1E3A8A";
const GRAY = "6B7280";

function h1(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_1, spacing: { before: 300, after: 150 } });
}
function h2(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_2, spacing: { before: 240, after: 120 } });
}
function p(text, opts = {}) {
  return new Paragraph({ children: [new TextRun({ text, ...opts })], spacing: { after: 120 } });
}
function bullet(text) {
  return new Paragraph({ text, bullet: { level: 0 }, spacing: { after: 60 } });
}
function kpiCell(label, value) {
  return new TableCell({
    width: { size: 25, type: WidthType.PERCENTAGE },
    shading: { type: ShadingType.CLEAR, fill: "EFF6FF" },
    margins: { top: 100, bottom: 100, left: 100, right: 100 },
    children: [
      new Paragraph({ children: [new TextRun({ text: label, size: 16, color: GRAY })] }),
      new Paragraph({ children: [new TextRun({ text: value, size: 26, bold: true, color: NAVY })] }),
    ],
  });
}

const children = [];

// ---------------- COVER ----------------
children.push(
  new Paragraph({ text: "", spacing: { before: 1600 } }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    children: [new TextRun({ text: "Business Intelligence Platform", bold: true, size: 56, color: NAVY })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 150, after: 300 },
    children: [new TextRun({ text: "Retail Sales & Customer Insights — Business Report", size: 30, color: GRAY })],
  }),
  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 600 },
    children: [new TextRun({ text: "Data Analyst Project  |  Jan 2022 – Dec 2024  |  4,000 customers · 297 SKUs · 72,000 orders", size: 20, color: GRAY })],
  }),
  new Paragraph({ children: [new PageBreak()] }),
);

// ---------------- EXECUTIVE SUMMARY ----------------
children.push(h1("Executive Summary"));
children.push(p(
  "This report analyzes three years (2022–2024) of retail transaction data covering customers, products, and orders across India. " +
  "The objective is to answer the core business questions every retail leadership team asks: which products and cities drive profit, " +
  "why sales are moving the way they are, which customers deserve retention investment, and where the business should focus next."
));

const kpiRows = [
  new TableRow({ children: [kpiCell("Total Revenue","₹187.3 Cr"), kpiCell("Total Profit","₹36.2 Cr"), kpiCell("Profit Margin","19.3%"), kpiCell("Total Orders","72,000")] }),
  new TableRow({ children: [kpiCell("Avg Order Value","₹26,019"), kpiCell("Repeat Customer Rate","94.8%"), kpiCell("Avg Discount Given","7.9%"), kpiCell("Revenue Growth (23→24)","−33.2%")] }),
];
children.push(new Table({ width: { size: 100, type: WidthType.PERCENTAGE }, rows: kpiRows }));
children.push(new Paragraph({ text: "", spacing: { after: 150 } }));

children.push(h2("Headline Findings"));
[
 "2023 was the company's peak year (₹80.3 Cr); 2024 revenue fell ~33% versus 2023 — the single most urgent issue for leadership (see Section 3).",
 "Just 28 of 297 SKUs (9.4% of the catalog) generate 69.8% of revenue (ABC 'Class A'); 17.5% of products drive 80% of revenue (Pareto).",
 "10 products are net loss-makers after cost, shipping, and discount — led by Sneakers v2, Formal Shirt v3, and Cricket Kit v2.",
 "94.8% of customers are repeat buyers, but the RFM segmentation shows 1,088 customers (27%) have already lapsed into 'Lost'.",
 "Nagpur, Ahmedabad, and Chennai are the top three revenue cities; the West and South regions together generate 59% of revenue.",
].forEach(t => children.push(bullet(t)));

children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------------- 1. SALES & PROFIT TRENDS ----------------
children.push(h1("1. Sales Performance & Trends"));
children.push(p("Monthly revenue and profit tracked closely together across the three-year window, with a pronounced festive-season " +
  "(October–December) peak each year and a visible step-down through 2024."));
children.push(new Paragraph({ children: [img(`${CHARTS}/01_monthly_sales_profit_trend.png`, 6.3)], alignment: AlignmentType.CENTER }));
children.push(new Paragraph({ children: [img(`${CHARTS}/02_quarterly_sales.png`, 5.2)], alignment: AlignmentType.CENTER, spacing:{before:200} }));

children.push(h2("Seasonality"));
children.push(p("The festive months (Oct–Dec) consistently outperform the rest of the year, consistent with Indian retail demand patterns. " +
  "This seasonality should anchor inventory build-up and marketing spend timing (see Section 8)."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------------- 2. PROFIT & PRODUCT ANALYSIS ----------------
children.push(h1("2. Profit & Product Analysis"));
children.push(new Paragraph({ children: [img(`${CHARTS}/03_top_bottom_products_profit.png`, 6.3)], alignment: AlignmentType.CENTER }));
children.push(p("Ten products are net loss-makers once cost of goods, shipping, and average discount are netted against sales — " +
  "led by Sneakers v2 (−₹13,726), Formal Shirt v3 (−₹9,817), and Cricket Kit v2 (−₹7,015). These are candidates for repricing, " +
  "discount caps, or discontinuation (Section 8)."));

children.push(h2("ABC Classification"));
children.push(new Paragraph({ children: [img(`${CHARTS}/11_abc_analysis.png`, 4.3)], alignment: AlignmentType.CENTER }));
const abcRows = [
  new TableRow({ children: ["Class","Products","Revenue Share","Interpretation"].map(t => new TableCell({shading:{type:ShadingType.CLEAR,fill:NAVY}, children:[new Paragraph({children:[new TextRun({text:t,bold:true,color:"FFFFFF",size:18})]})]})) }),
  new TableRow({ children: ["A","28 (9.4%)","69.8%","Critical — never stock out, protect margin"].map(t => new TableCell({children:[new Paragraph(t)]})) }),
  new TableRow({ children: ["B","70 (23.6%)","20.2%","Steady performers — monitor, optimize pricing"].map(t => new TableCell({children:[new Paragraph(t)]})) }),
  new TableRow({ children: ["C","199 (67.0%)","10.0%","Long tail — candidates for rationalization"].map(t => new TableCell({children:[new Paragraph(t)]})) }),
];
children.push(new Table({ width:{size:100,type:WidthType.PERCENTAGE}, rows: abcRows }));

children.push(h2("Pareto Analysis"));
children.push(new Paragraph({ children: [img(`${CHARTS}/12_pareto_analysis.png`, 6.3)], alignment: AlignmentType.CENTER, spacing:{before:150} }));
children.push(p("17.5% of the product catalog (52 of 297 SKUs) generates 80% of total revenue — a textbook Pareto pattern that argues for " +
  "concentrating merchandising, inventory, and marketing budget on a well-defined core assortment."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------------- 3. WHY ARE SALES DECREASING ----------------
children.push(h1("3. Why Are Sales Decreasing?"));
children.push(p("Revenue declined ~33% from 2023 (₹80.3 Cr) to 2024 (₹53.6 Cr) — the most consequential trend in the dataset. " +
  "Three contributing patterns stand out:"));
[
 "RFM decay: 1,088 customers (27% of the base) have moved into the 'Lost' segment — long recency, low frequency — meaning a large share of historically active buyers has gone quiet.",
 "Category softness: several high-volume categories show declining average order value quarter-over-quarter, suggesting either price sensitivity or reduced basket sizes among returning customers.",
 "Discount-margin mix: 7.9% average discounting combined with a 19.3% overall margin leaves limited room to defend revenue through further price cuts without harming profit further.",
].forEach(t => children.push(bullet(t)));
children.push(p("The recommended response is retention-first (win back the 'At Risk' and 'Lost' segments) rather than acquisition-first, " +
  "since the customer base itself is not shrinking — its engagement is. See Sections 5 and 8."));

// ---------------- 4. CUSTOMER ANALYSIS ----------------
children.push(h1("4. Customer Analysis"));
children.push(new Paragraph({ children: [img(`${CHARTS}/04_top_customers.png`, 6.3)], alignment: AlignmentType.CENTER }));
children.push(new Paragraph({ children: [img(`${CHARTS}/05_repeat_vs_onetime.png`, 3.6)], alignment: AlignmentType.CENTER, spacing:{before:150} }));
children.push(p("94.8% of customers have purchased more than once — a strong repeat-purchase foundation — but this masks the RFM erosion " +
  "described above. Retention economics here matter more than acquisition."));

children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------------- 5. RFM SEGMENTATION ----------------
children.push(h1("5. RFM Customer Segmentation"));
children.push(p("Each customer was scored 1–5 on Recency, Frequency, and Monetary value (quintile-based) and grouped into six lifecycle segments:"));
children.push(new Paragraph({ children: [img(`${CHARTS}/10_rfm_segments.png`, 5.7)], alignment: AlignmentType.CENTER }));
const rfmRows = [
  new TableRow({ children: ["Segment","Customers","Recommended Action"].map(t => new TableCell({shading:{type:ShadingType.CLEAR,fill:NAVY}, children:[new Paragraph({children:[new TextRun({text:t,bold:true,color:"FFFFFF",size:18})]})]})) }),
  ...[
    ["Champions","993","Reward, upsell, ask for referrals — protect this base"],
    ["Loyal Customers","542","Nurture with loyalty perks, early access to new products"],
    ["Potential Loyalist","729","Targeted engagement to convert into Loyal/Champion"],
    ["New Customers","223","Onboarding journeys, second-purchase incentives"],
    ["At Risk","300","Win-back campaigns before they lapse further"],
    ["Lost Customers","1,088","Low-cost reactivation offers; deprioritize if unresponsive"],
  ].map(r => new TableRow({ children: r.map(t => new TableCell({children:[new Paragraph(t)]})) }))
];
children.push(new Table({ width:{size:100,type:WidthType.PERCENTAGE}, rows: rfmRows }));

children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------------- 6. REGIONAL ANALYSIS ----------------
children.push(h1("6. Regional Analysis"));
children.push(new Paragraph({ children: [img(`${CHARTS}/07_region_revenue.png`, 4.6)], alignment: AlignmentType.CENTER }));
children.push(new Paragraph({ children: [img(`${CHARTS}/06_city_revenue_best_worst.png`, 6.3)], alignment: AlignmentType.CENTER, spacing:{before:150} }));
children.push(p("Nagpur (₹10.2 Cr), Ahmedabad (₹8.4 Cr), and Chennai (₹8.1 Cr) are the top three revenue cities. " +
  "The West and South regions together contribute 59% of revenue — a natural focus for expansion — while the Central region " +
  "(anchored by Madhya Pradesh) is comparatively under-penetrated and a candidate for market-development investment."));
children.push(new Paragraph({ children: [img(`${CHARTS}/21_sunburst_geography.png`, 4.7)], alignment: AlignmentType.CENTER, spacing:{before:150} }));

children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------------- 7. DEEPER ANALYTICS ----------------
children.push(h1("7. Deeper Analytics"));
children.push(h2("Cohort Retention"));
children.push(p("Monthly acquisition cohorts were tracked for retention in each subsequent month. Retention drops sharply after month 1 " +
  "for most cohorts, reinforcing the case for structured onboarding and early lifecycle engagement."));
children.push(new Paragraph({ children: [img(`${CHARTS}/13_cohort_retention.png`, 6.3)], alignment: AlignmentType.CENTER }));

children.push(h2("Profit Bridge"));
children.push(p("Gross sales of ₹187.3 Cr are reduced by cost of goods (₹158.7 Cr), discounts (₹16.8 Cr), and shipping (₹1.5 Cr) to arrive at ₹36.2 Cr net profit."));
children.push(new Paragraph({ children: [img(`${CHARTS}/22_waterfall_profit_bridge.png`, 5.7)], alignment: AlignmentType.CENTER }));

children.push(h2("Frequently Co-Purchased Products"));
children.push(p("A market-basket pass (same customer, same week) surfaced consistent pairings — most notably Study Chair v2 " +
  "appearing alongside Curtain Set v2, Mixer Grinder, and Yoga Mat v2 — a signal for cross-category bundling (Section 8)."));

children.push(h2("Customer Engagement Funnel"));
children.push(new Paragraph({ children: [img(`${CHARTS}/23_funnel_customer_engagement.png`, 5.4)], alignment: AlignmentType.CENTER }));

children.push(new Paragraph({ children: [new PageBreak()] }));

// ---------------- 8. RECOMMENDATIONS ----------------
children.push(h1("8. Business Recommendations"));
children.push(p("The following actions are prioritized by expected impact against the findings above."));

function recBlock(title, items) {
  children.push(h2(title));
  items.forEach(t => children.push(bullet(t)));
}

recBlock("Arrest the 2024 Revenue Decline", [
  "Launch a win-back campaign targeted at the 300 'At Risk' and 1,088 'Lost' RFM segments before further lapse — personalized offers, not blanket discounts.",
  "Investigate the Q4 2024 shortfall against Q4 2023 by category to isolate whether the decline is broad-based or concentrated in specific SKUs.",
]);

recBlock("Protect and Grow Profit", [
  "Reduce or remove discounts on already-profitable Class A products where demand is inelastic; redirect discount budget toward Class C clearance instead.",
  "Reprice or discontinue the 10 confirmed loss-making products (Sneakers v2, Formal Shirt v3, Cricket Kit v2, and others) unless they serve a strategic assortment purpose.",
  "Cap maximum discount tiers — orders discounted above 20% show materially thinner margins with limited incremental profit benefit.",
]);

recBlock("Inventory & Merchandising", [
  "Prioritize stock availability for the 28 Class-A SKUs that generate 70% of revenue; a stock-out here has outsized revenue impact.",
  "Rationalize the long tail — 199 Class-C products contribute only 10% of revenue; consolidate SKUs or move slow movers to clearance.",
  "Build pre-festive-season (Sep–Oct) inventory ahead of the recurring Oct–Dec demand peak.",
]);

recBlock("Customer Retention & Growth", [
  "Stand up a lifecycle program: onboarding for New Customers, loyalty perks for Loyal/Champions, and automated win-back triggers for At-Risk customers.",
  "Bundle frequently co-purchased items (e.g., Study Chair v2 with Curtain Set v2 or Mixer Grinder) as cross-category kits to lift average order value.",
  "Expand marketing investment in the West and South regions where revenue concentration is highest, while testing targeted campaigns in the under-penetrated Central region.",
]);

children.push(new Paragraph({ text: "", spacing: { before: 300 } }));
children.push(p("Prepared as part of the Retail Business Intelligence Platform project — see the accompanying SQL query bank, Power BI setup guide, and Excel workbook for the underlying data and calculations.", { italics: true, size: 18, color: GRAY }));

// ---------------- DOCUMENT ----------------
const doc = new Document({
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 }, // US Letter
        margin: { top: 1000, bottom: 1000, left: 1100, right: 1100 },
      },
    },
    headers: {
      default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Retail BI Platform — Business Report", size: 16, color: GRAY })] })] }),
    },
    footers: {
      default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 16, color: GRAY })] })] }),
    },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(OUT, buf);
  console.log("Report written:", OUT);
});
