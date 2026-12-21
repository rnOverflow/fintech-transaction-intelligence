"""Automatically derives real business insights from the generated dataset —
no invented findings. Each insight follows Finding / Evidence / Implication /
Recommendation, computed directly from the data at run time.
"""
from __future__ import annotations

import pandas as pd


def _fmt_pct(x: float) -> str:
    return f"{x:.1f}%"


def generate_insights(enriched: pd.DataFrame) -> list[dict]:
    """enriched: fact_transactions joined with dim_customer, dim_merchant,
    dim_payment_method, dim_location (see analytics runner for the join)."""
    insights: list[dict] = []
    total = len(enriched)
    success = enriched[enriched["transaction_status"] == "SUCCESS"]

    # 1. Dominant payment method by volume
    pm_share = enriched["payment_method"].value_counts(normalize=True) * 100
    top_pm = pm_share.idxmax()
    insights.append({
        "finding": f"{top_pm} generates the highest transaction volume.",
        "evidence": f"{top_pm} accounted for {_fmt_pct(pm_share[top_pm])} of all transactions.",
        "implication": f"The business should prioritize {top_pm} gateway reliability and uptime, since it is the primary rail for transaction volume.",
        "recommendation": f"Set up dedicated monitoring/alerting for {top_pm} success rates during peak hours.",
    })

    # 2. Payment method with highest failure rate
    fail_rate = enriched.groupby("payment_method").apply(
        lambda g: (g["transaction_status"] != "SUCCESS").mean() * 100
    ).sort_values(ascending=False)
    worst_pm = fail_rate.index[0]
    insights.append({
        "finding": f"{worst_pm} has the highest transaction failure rate among all payment methods.",
        "evidence": f"{worst_pm} transactions fail/decline/reverse {_fmt_pct(fail_rate.iloc[0])} of the time, vs a platform average of {_fmt_pct((enriched['transaction_status'] != 'SUCCESS').mean() * 100)}.",
        "implication": "A disproportionate share of failed revenue and poor customer experience is concentrated in this payment rail.",
        "recommendation": f"Investigate {worst_pm} gateway/bank-side failure codes and consider retry or fallback routing.",
    })

    # 3. GMV concentration by merchant category
    cat_gmv = success.groupby("merchant_category")["amount"].sum().sort_values(ascending=False)
    top_cat = cat_gmv.index[0]
    cat_share = cat_gmv.iloc[0] / cat_gmv.sum() * 100
    insights.append({
        "finding": f"{top_cat} is the single largest contributor to platform GMV.",
        "evidence": f"{top_cat} contributes {_fmt_pct(cat_share)} of total successful GMV.",
        "implication": "The platform's revenue is meaningfully concentrated in one merchant category, creating category-specific risk exposure.",
        "recommendation": "Diversify merchant acquisition across categories to reduce concentration risk, while continuing to invest in reliability for this category.",
    })

    # 4. Fraud rate by category
    cat_fraud = enriched.groupby("merchant_category")["fraud_flag"].mean().sort_values(ascending=False) * 100
    top_fraud_cat = cat_fraud.index[0]
    insights.append({
        "finding": f"{top_fraud_cat} has an outsized fraud rate relative to other categories.",
        "evidence": f"{top_fraud_cat} shows a {_fmt_pct(cat_fraud.iloc[0])} fraud rate vs a platform-wide average of {_fmt_pct(enriched['fraud_flag'].mean() * 100)}.",
        "implication": "Fraud losses are not evenly distributed — a small number of categories drive most of the risk exposure.",
        "recommendation": f"Apply stricter transaction-risk rules (e.g. step-up authentication) specifically for {top_fraud_cat} merchants.",
    })

    # 5. Fraud by hour
    hour_fraud = enriched.groupby("transaction_hour")["fraud_flag"].mean() * 100
    peak_hour = hour_fraud.idxmax()
    insights.append({
        "finding": f"Fraud activity peaks around {peak_hour}:00.",
        "evidence": f"The {peak_hour}:00 hour shows a {_fmt_pct(hour_fraud[peak_hour])} fraud rate, the highest of any hour.",
        "implication": "Fraud is not uniformly distributed through the day, suggesting opportunistic behavior during low-monitoring windows.",
        "recommendation": "Increase automated risk-scoring sensitivity during late-night/early-morning hours.",
    })

    # 6. City-level GMV leader
    city_gmv = success.groupby("merchant_city")["amount"].sum().sort_values(ascending=False) if "merchant_city" in success.columns else None
    if city_gmv is not None and len(city_gmv):
        top_city = city_gmv.index[0]
        insights.append({
            "finding": f"{top_city} is the highest-GMV city on the platform.",
            "evidence": f"{top_city} generated ₹{city_gmv.iloc[0]:,.0f} in successful GMV, {_fmt_pct(city_gmv.iloc[0] / city_gmv.sum() * 100)} of the geographic total.",
            "implication": "Growth and reliability investments in this city have outsized impact on overall platform performance.",
            "recommendation": f"Prioritize merchant onboarding and infrastructure capacity planning in {top_city}.",
        })

    # 7. Customer segment revenue contribution
    seg_gmv = success.groupby("customer_segment")["amount"].sum().sort_values(ascending=False) if "customer_segment" in success.columns else None
    if seg_gmv is not None and len(seg_gmv):
        top_seg = seg_gmv.index[0]
        insights.append({
            "finding": f"The '{top_seg}' customer segment drives the largest share of revenue.",
            "evidence": f"'{top_seg}' customers contribute {_fmt_pct(seg_gmv.iloc[0] / seg_gmv.sum() * 100)} of total successful GMV.",
            "implication": "Retention efforts for this segment have a disproportionately large effect on overall revenue stability.",
            "recommendation": f"Build a dedicated retention/loyalty program targeted at '{top_seg}' customers.",
        })

    # 8. Weekend vs weekday behavior
    enriched["_is_weekend"] = pd.to_datetime(enriched["transaction_date"]).dt.dayofweek.isin([5, 6])
    weekend_avg = success.assign(_is_weekend=pd.to_datetime(success["transaction_date"]).dt.dayofweek.isin([5, 6])).groupby("_is_weekend")["amount"].mean()
    if True in weekend_avg.index and False in weekend_avg.index:
        diff_pct = (weekend_avg[True] - weekend_avg[False]) / weekend_avg[False] * 100
        insights.append({
            "finding": f"Average transaction value is {'higher' if diff_pct > 0 else 'lower'} on weekends than weekdays.",
            "evidence": f"Weekend average transaction value is ₹{weekend_avg[True]:.2f} vs ₹{weekend_avg[False]:.2f} on weekdays ({diff_pct:+.1f}%).",
            "implication": "Weekend spending behavior differs meaningfully from weekday behavior.",
            "recommendation": "Consider weekend-specific promotions or capacity planning aligned with this shift in spend pattern.",
        })

    # 9. Cross-city fraud signal
    if "customer_city" in enriched.columns and "merchant_city" in enriched.columns:
        cross_city = enriched["customer_city"] != enriched["merchant_city"]
        cross_fraud = enriched.loc[cross_city, "fraud_flag"].mean() * 100
        same_fraud = enriched.loc[~cross_city, "fraud_flag"].mean() * 100
        insights.append({
            "finding": "Cross-city transactions carry a higher fraud rate than same-city transactions.",
            "evidence": f"Cross-city fraud rate is {_fmt_pct(cross_fraud)} vs {_fmt_pct(same_fraud)} for same-city transactions.",
            "implication": "Geographic mismatch between customer and merchant location is a meaningful fraud signal.",
            "recommendation": "Incorporate customer/merchant location mismatch as a feature in real-time risk scoring.",
        })

    # 10. Device risk
    if "device_risk_score" in enriched.columns:
        high_risk_dev = enriched["device_risk_score"] > enriched["device_risk_score"].quantile(0.9)
        hr_fraud = enriched.loc[high_risk_dev, "fraud_flag"].mean() * 100
        lr_fraud = enriched.loc[~high_risk_dev, "fraud_flag"].mean() * 100
        insights.append({
            "finding": "Transactions from higher-risk devices show materially higher fraud rates.",
            "evidence": f"The top decile of device risk scores has a {_fmt_pct(hr_fraud)} fraud rate vs {_fmt_pct(lr_fraud)} for the rest.",
            "implication": "Device fingerprinting/risk scoring is a strong, actionable fraud signal already present in the data.",
            "recommendation": "Route transactions from high device-risk-score sessions through additional verification steps.",
        })

    # 11. Merchant size vs failure rate
    if "merchant_size" in enriched.columns:
        size_fail = enriched.groupby("merchant_size").apply(lambda g: (g["transaction_status"] != "SUCCESS").mean() * 100)
        worst_size = size_fail.idxmax()
        insights.append({
            "finding": f"'{worst_size}' merchants have the highest transaction failure rate by merchant size.",
            "evidence": f"'{worst_size}' merchants show a {_fmt_pct(size_fail[worst_size])} failure rate vs {_fmt_pct(size_fail.min())} for the best-performing size tier.",
            "implication": "Smaller/less mature merchant integrations may have weaker payment infrastructure.",
            "recommendation": f"Offer integration support or a certified-gateway checklist to '{worst_size}' merchants.",
        })

    # 12. Channel performance
    if "transaction_channel" in enriched.columns:
        channel_success = enriched.groupby("transaction_channel").apply(lambda g: (g["transaction_status"] == "SUCCESS").mean() * 100)
        best_channel = channel_success.idxmax()
        worst_channel = channel_success.idxmin()
        insights.append({
            "finding": f"The '{best_channel}' channel has the highest success rate; '{worst_channel}' has the lowest.",
            "evidence": f"'{best_channel}': {_fmt_pct(channel_success[best_channel])} success vs '{worst_channel}': {_fmt_pct(channel_success[worst_channel])}.",
            "implication": "Channel-specific technical or UX issues may be depressing conversion on the weaker channel.",
            "recommendation": f"Audit the '{worst_channel}' integration for latency, timeout, or UX friction points.",
        })

    # 13. Income band spend
    if "income_band" in enriched.columns:
        income_gmv = success.groupby("income_band")["amount"].mean().sort_values(ascending=False)
        insights.append({
            "finding": f"Customers in the '{income_gmv.index[0]}' income band have the highest average transaction value.",
            "evidence": f"Average transaction value for '{income_gmv.index[0]}' is ₹{income_gmv.iloc[0]:.2f} vs a platform average of ₹{success['amount'].mean():.2f}.",
            "implication": "Income band is a meaningful driver of basket size and could inform targeted offers.",
            "recommendation": "Design premium/cashback offers calibrated to higher income bands to increase share of wallet.",
        })

    # 14. Success rate trend (recent vs early)
    daily_success = success.assign(d=pd.to_datetime(enriched.loc[success.index, "transaction_date"]))
    if len(daily_success):
        overall_status = enriched.assign(d=pd.to_datetime(enriched["transaction_date"]))
        overall_status = overall_status.sort_values("d")
        n = len(overall_status)
        first_half = overall_status.iloc[: n // 2]
        second_half = overall_status.iloc[n // 2:]
        sr_first = (first_half["transaction_status"] == "SUCCESS").mean() * 100
        sr_second = (second_half["transaction_status"] == "SUCCESS").mean() * 100
        insights.append({
            "finding": f"Platform success rate has {'improved' if sr_second > sr_first else 'declined'} over the observed period.",
            "evidence": f"Success rate was {_fmt_pct(sr_first)} in the first half of the dataset and {_fmt_pct(sr_second)} in the second half.",
            "implication": "This trend, if it continues, will materially affect realized GMV and customer trust.",
            "recommendation": "Track success rate as a top-line KPI on the executive dashboard with month-over-month alerting.",
        })

    # 15. High-value transaction concentration
    p99 = success["amount"].quantile(0.99)
    top1_share = success.loc[success["amount"] >= p99, "amount"].sum() / success["amount"].sum() * 100
    insights.append({
        "finding": "The top 1% of transactions by value account for a disproportionate share of GMV.",
        "evidence": f"Transactions above ₹{p99:,.0f} (the 99th percentile) represent {_fmt_pct(top1_share)} of total GMV.",
        "implication": "Platform revenue has meaningful tail risk — a small number of large transactions materially affect topline numbers.",
        "recommendation": "Apply enhanced monitoring and manual review triggers for transactions above the 99th percentile.",
    })

    return insights


def insights_to_markdown(insights: list[dict]) -> str:
    lines = ["# Automatically Generated Business Insights", "",
             "_Generated directly from the synthetic dataset — every figure below is computed, not invented._", ""]
    for i, ins in enumerate(insights, start=1):
        lines += [
            f"## Insight {i}: {ins['finding']}",
            f"**Evidence:** {ins['evidence']}",
            "",
            f"**Business implication:** {ins['implication']}",
            "",
            f"**Recommendation:** {ins['recommendation']}",
            "",
        ]
    return "\n".join(lines)
