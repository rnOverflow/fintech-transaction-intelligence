# Business Questions

These are the real-world questions this platform is designed to answer,
grouped by the analytics area that addresses them. Each maps to one or more
SQL queries in `sql/` or a page in the Streamlit dashboard / Power BI report.

## Revenue

1. Which payment method generates the highest GMV?
2. What is the month-over-month revenue growth rate?
3. What is the average transaction value, and how does it vary by customer segment?
4. Which merchant categories contribute the most to total revenue?
5. Which cities generate the highest revenue?
6. Is revenue trending up or down over the observed period?

## Customer

7. How many customers are active in a given month?
8. How many new customers are acquired per month, and via which channel?
9. What percentage of customers return in a subsequent month?
10. Who are the top 20 customers by lifetime spend?
11. What is the estimated Customer Lifetime Value (CLV), and which customers have the highest CLV?
12. How do customers segment using RFM (Champions, At Risk, Hibernating, etc.)?
13. What is the month-1 retention rate for a signup cohort?
14. Which customers are dormant (no activity in 90+ days), and how many are there?
15. Which customer segment contributes the most revenue?

## Merchant

16. Which merchants generate the most GMV?
17. Which merchants are growing fastest quarter-over-quarter?
18. Which merchants are declining, and might need account-management attention?
19. How concentrated is revenue among the top merchants (the "whale" problem)?
20. Which merchant categories perform best on GMV, AOV, and fraud rate?
21. Do larger merchants have better transaction success rates than smaller ones?

## Payment Methods

22. Which payment method has the highest transaction failure rate?
23. What is the success rate trend for each payment method over time?
24. How does average transaction value differ across payment methods?
25. Is there a statistically significant difference in transaction value between UPI and Credit Card?

## Fraud

26. What is the platform's overall fraud rate, and how much GMV is at risk?
27. Which payment method carries the highest fraud rate?
28. Which merchant categories have unusually high fraud rates?
29. At what hours of the day does fraud activity peak?
30. Which cities show elevated fraud rates?
31. Are cross-city transactions (customer city ≠ merchant city) riskier than same-city ones?
32. Do higher-risk devices correlate with higher fraud rates?

## Geography

33. How does GMV break down by state and region?
34. Which cities should be prioritized for merchant-acquisition investment?

## Cohort & Retention

35. What does the monthly cohort retention matrix look like (M0–M6)?
36. Are more recent signup cohorts retaining better or worse than earlier ones?

## Operations & Forecasting

37. What is the hourly transaction load, for capacity planning purposes?
38. What would a 7-day rolling GMV trend look like, smoothing out daily noise?
39. What is the forecasted transaction volume/GMV for the next 30 days?
40. Which forecasting approach (naive, moving average, or linear regression) performs best on this data?
