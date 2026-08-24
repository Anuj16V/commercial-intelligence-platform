# AI-Powered Commercial Intelligence Platform

An end-to-end commercial intelligence platform that combines sales analytics, customer conversation intelligence, pricing diagnostics, and recommendation generation to support data-driven sales decisions.

---

## Business Problem

Sales organizations generate large amounts of opportunity, customer, pricing, and conversation data.

However, sales teams often face several challenges:

- Which opportunities should receive immediate attention?
- Which customer segments generate the most value?
- Where are opportunities being lost?
- Which objections are most common?
- How does discounting affect win rate and profitability?
- Which pricing strategy provides the best balance between conversion and margin?

This project addresses these questions through a unified commercial intelligence platform.

---

## Solution

The platform combines:

1. Sales performance analytics
2. Customer segmentation
3. Sales funnel analysis
4. Pricing diagnostics
5. What-if pricing simulation
6. NLP-based customer conversation analysis
7. Opportunity prioritization
8. Rule-based commercial recommendations
9. Executive decision summaries

The goal is not only to visualize historical data, but to convert analysis into actionable commercial decisions.

---

## Key Features

### 1. Executive Overview

Provides high-level commercial KPIs:

- Total Opportunities
- Open Pipeline Value
- Revenue
- Win Rate
- Profit Margin

The dashboard provides decision-makers with a quick overview of commercial performance.

---

### 2. Customer Segment Analysis

Analyzes performance across:

- Enterprise
- Mid-Market
- SMB
- Startup

Metrics include:

- Opportunity volume
- Won deals
- Revenue
- Profit
- Win rate
- Profit margin
- Average discount

This helps identify high-value and high-conversion customer segments.

---

### 3. Sales Funnel Analysis

Tracks opportunities across:

```text
Qualified
    ↓
Proposal
    ↓
Negotiation
    ↓
Closed Won / Closed Lost



                 SALES DATA
                     │
                     ▼
             Data Processing
                     │
          ┌──────────┴──────────┐
          ▼                     ▼
   Commercial Analytics    Customer Data
          │                     │
          ▼                     ▼
 Segment / Funnel /       Customer Features
 Pricing Analysis               │
          │                     ▼
          │                NLP Analysis
          │                     │
          │          ┌──────────┼──────────┐
          │          ▼          ▼          ▼
          │       Intent    Sentiment   Objections
          │          │          │          │
          └──────────┴──────────┴──────────┘
                           │
                           ▼
                 Recommendation Engine
                           │
                           ▼
                  Streamlit Dashboard
                           │
                           ▼
                 Business Decisions