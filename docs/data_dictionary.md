# Data Dictionary

## fact_transactions
Grain: one row per transaction attempt (including failed/declined/reversed).

| Column | Type | Description |
|---|---|---|
| transaction_id | BIGINT (PK) | Unique transaction identifier |
| customer_id | INTEGER (FK → dim_customer) | Customer who initiated the transaction |
| merchant_id | INTEGER (FK → dim_merchant) | Merchant receiving the transaction |
| account_id | BIGINT | Customer's account used for this transaction (a customer may have 1-2) |
| transaction_timestamp | TIMESTAMP | Exact date+time of the transaction |
| transaction_date | DATE (FK → dim_date) | Date component, for fast date-based joins/filters |
| transaction_hour | SMALLINT (0-23) | Hour of day |
| amount | NUMERIC(14,2) | Transaction amount in INR |
| currency | VARCHAR(3) | Always 'INR' in this dataset |
| payment_method_id | SMALLINT (FK) | UPI / Credit Card / Debit Card / Net Banking / Wallet |
| merchant_category_id | SMALLINT (FK) | Merchant category (e.g. Grocery, Travel, Jewellery) |
| location_id | SMALLINT (FK) | Transaction (merchant) city |
| device_id | INTEGER (FK) | Device used for the transaction |
| transaction_status | VARCHAR(10) | SUCCESS / FAILED / DECLINED / REVERSED |
| fraud_flag | BOOLEAN | True if the risk-scoring model flagged this transaction |
| fraud_type | VARCHAR(40) | One of 7 fraud categories, populated only when fraud_flag=True |
| processing_fee | NUMERIC(10,2) | Fee charged on SUCCESS transactions, varies by payment method |
| customer_age | SMALLINT | Denormalized from dim_customer at transaction time |
| customer_gender | VARCHAR(10) | Denormalized from dim_customer |
| customer_income_band | VARCHAR(10) | Denormalized from dim_customer |
| transaction_channel | VARCHAR(10) | App / Web / POS / API |

## dim_customer
| Column | Description |
|---|---|
| customer_id | Primary key |
| customer_name | Synthetic Indian name |
| age | 18-75 |
| gender | Male / Female / Other |
| city, state | Customer's home location |
| customer_segment | Behavioral segment: Low-Value, Regular, High-Value, At-Risk, New, Dormant |
| income_band | <3L, 3L-6L, 6L-10L, 10L-20L, 20L+ (annual, INR) |
| signup_date | Date the customer joined the platform |
| acquisition_channel | Organic, Referral, Paid Social, Paid Search, Partner Bank, Affiliate |

## dim_merchant
| Column | Description |
|---|---|
| merchant_id | Primary key |
| merchant_name | Synthetic business name |
| merchant_category | One of 20 categories (e.g. Grocery & Supermarket, Travel & Airlines) |
| merchant_category_group | Higher-level grouping (Essentials, Food & Dining, E-commerce, Travel, Entertainment, Automotive, Services, Retail) |
| city, state | Merchant's location |
| merchant_size | Small / Medium / Large / Enterprise |
| onboarding_date | Date the merchant joined the platform |
| growth_trend | Growing / Stable / Declining (drives transaction-volume patterns in the generator) |

## dim_payment_method
| payment_method | payment_category |
|---|---|
| UPI | Real-Time Payment |
| Credit Card | Card |
| Debit Card | Card |
| Net Banking | Bank Transfer |
| Wallet | Digital Wallet |

## dim_location
15 Indian cities with state, region, and latitude/longitude (Bengaluru,
Mumbai, Delhi, Hyderabad, Chennai, Pune, Kolkata, Ahmedabad, Jaipur, Lucknow,
Kanpur, Noida, Gurugram, Chandigarh, Kochi).

## dim_device
| Column | Description |
|---|---|
| device_id | Primary key |
| device_type | Mobile - Android / Mobile - iOS / Desktop / Tablet / POS Terminal |
| operating_system | Derived from device_type |
| device_risk_score | 0-1, used as a fraud-model input |

## dim_date
Standard date dimension: date, year, quarter, month, month_name, week, day,
day_name, weekend_flag, holiday_flag (a small fixed set of Indian public
holidays).

## dim_merchant_category
Bridges `fact_transactions.merchant_category_id` to the category name and
category group, generated alongside the fact table so category IDs stay
consistent across a generation run.
