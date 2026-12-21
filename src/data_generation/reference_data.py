"""Static reference/lookup data used by the synthetic data generator.

Kept separate from generation logic so the "world" the generator draws from
(cities, categories, names, payment methods...) is easy to inspect and extend.
"""
from __future__ import annotations

# city -> (state, region, latitude, longitude)
INDIAN_CITIES: dict[str, tuple[str, str, float, float]] = {
    "Bengaluru": ("Karnataka", "South", 12.9716, 77.5946),
    "Mumbai": ("Maharashtra", "West", 19.0760, 72.8777),
    "Delhi": ("Delhi", "North", 28.7041, 77.1025),
    "Hyderabad": ("Telangana", "South", 17.3850, 78.4867),
    "Chennai": ("Tamil Nadu", "South", 13.0827, 80.2707),
    "Pune": ("Maharashtra", "West", 18.5204, 73.8567),
    "Kolkata": ("West Bengal", "East", 22.5726, 88.3639),
    "Ahmedabad": ("Gujarat", "West", 23.0225, 72.5714),
    "Jaipur": ("Rajasthan", "North", 26.9124, 75.7873),
    "Lucknow": ("Uttar Pradesh", "North", 26.8467, 80.9462),
    "Kanpur": ("Uttar Pradesh", "North", 26.4499, 80.3319),
    "Noida": ("Uttar Pradesh", "North", 28.5355, 77.3910),
    "Gurugram": ("Haryana", "North", 28.4595, 77.0266),
    "Chandigarh": ("Chandigarh", "North", 30.7333, 76.7794),
    "Kochi": ("Kerala", "South", 9.9312, 76.2673),
}

# Relative population/activity weight per city (drives customer & merchant density)
CITY_WEIGHTS: dict[str, float] = {
    "Bengaluru": 1.00, "Mumbai": 1.00, "Delhi": 0.95, "Hyderabad": 0.75,
    "Chennai": 0.70, "Pune": 0.65, "Kolkata": 0.55, "Ahmedabad": 0.45,
    "Jaipur": 0.35, "Gurugram": 0.55, "Noida": 0.45, "Lucknow": 0.35,
    "Kanpur": 0.25, "Chandigarh": 0.25, "Kochi": 0.30,
}

# merchant_category -> merchant_category_group
MERCHANT_CATEGORIES: dict[str, str] = {
    "Grocery & Supermarket": "Essentials",
    "Pharmacy & Health": "Essentials",
    "Utilities & Bill Pay": "Essentials",
    "Food Delivery": "Food & Dining",
    "Restaurants & Dining": "Food & Dining",
    "E-commerce - Fashion": "E-commerce",
    "E-commerce - Electronics": "E-commerce",
    "E-commerce - General": "E-commerce",
    "Travel & Airlines": "Travel",
    "Hotels & Lodging": "Travel",
    "Ride Hailing": "Travel",
    "Entertainment & Streaming": "Entertainment",
    "Gaming": "Entertainment",
    "Fuel & Automotive": "Automotive",
    "Education": "Services",
    "Financial Services": "Services",
    "Insurance": "Services",
    "Home Services": "Services",
    "Electronics & Appliances": "Retail",
    "Jewellery & Luxury": "Retail",
}

# Relative "riskiness" of a category for fraud modelling (higher = more suspicious)
CATEGORY_RISK_WEIGHT: dict[str, float] = {
    "Jewellery & Luxury": 0.9,
    "Electronics & Appliances": 0.7,
    "E-commerce - Electronics": 0.65,
    "Financial Services": 0.6,
    "Travel & Airlines": 0.5,
    "Hotels & Lodging": 0.45,
    "Gaming": 0.55,
    "E-commerce - Fashion": 0.3,
    "E-commerce - General": 0.35,
    "Entertainment & Streaming": 0.2,
    "Ride Hailing": 0.25,
    "Restaurants & Dining": 0.15,
    "Food Delivery": 0.15,
    "Fuel & Automotive": 0.2,
    "Home Services": 0.2,
    "Education": 0.1,
    "Insurance": 0.2,
    "Grocery & Supermarket": 0.05,
    "Pharmacy & Health": 0.05,
    "Utilities & Bill Pay": 0.05,
}

PAYMENT_METHODS: dict[str, str] = {
    "UPI": "Real-Time Payment",
    "Credit Card": "Card",
    "Debit Card": "Card",
    "Net Banking": "Bank Transfer",
    "Wallet": "Digital Wallet",
}

# Relative usage share (India-skewed towards UPI)
PAYMENT_METHOD_WEIGHTS: dict[str, float] = {
    "UPI": 0.52,
    "Debit Card": 0.18,
    "Credit Card": 0.15,
    "Wallet": 0.10,
    "Net Banking": 0.05,
}

PAYMENT_METHOD_RISK_WEIGHT: dict[str, float] = {
    "UPI": 0.25,
    "Credit Card": 0.55,
    "Debit Card": 0.35,
    "Net Banking": 0.20,
    "Wallet": 0.40,
}

DEVICE_TYPES = ["Mobile - Android", "Mobile - iOS", "Desktop", "Tablet", "POS Terminal"]
OPERATING_SYSTEMS = {
    "Mobile - Android": "Android",
    "Mobile - iOS": "iOS",
    "Desktop": "Windows/macOS",
    "Tablet": "iPadOS/Android",
    "POS Terminal": "Embedded",
}

TRANSACTION_CHANNELS = ["App", "Web", "POS", "API"]

MERCHANT_SIZES = ["Small", "Medium", "Large", "Enterprise"]
MERCHANT_SIZE_WEIGHTS = [0.55, 0.30, 0.12, 0.03]

CUSTOMER_SEGMENTS_BEHAVIOR = [
    "Low-Value", "Regular", "High-Value", "At-Risk", "New", "Dormant",
]
CUSTOMER_SEGMENT_WEIGHTS = [0.30, 0.32, 0.10, 0.10, 0.10, 0.08]

INCOME_BANDS = ["<3L", "3L-6L", "6L-10L", "10L-20L", "20L+"]
INCOME_BAND_WEIGHTS = [0.20, 0.30, 0.25, 0.17, 0.08]

ACQUISITION_CHANNELS = ["Organic", "Referral", "Paid Social", "Paid Search", "Partner Bank", "Affiliate"]

FRAUD_TYPES = [
    "Card Testing",
    "Account Takeover",
    "Unusual Location",
    "High Value Transaction",
    "Rapid Multiple Transactions",
    "Suspicious Merchant",
    "Device Anomaly",
]

TRANSACTION_STATUSES = ["SUCCESS", "FAILED", "DECLINED", "REVERSED"]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Rohan", "Kabir", "Aryan", "Dhruv", "Karthik",
    "Ananya", "Diya", "Saanvi", "Aadhya", "Myra", "Anika", "Ira", "Kiara",
    "Meera", "Riya", "Isha", "Pooja", "Neha", "Priya", "Sneha", "Kavya",
    "Rahul", "Amit", "Vikram", "Suresh", "Ramesh", "Rajesh", "Deepak",
    "Sanjay", "Arun", "Nikhil", "Varun", "Siddharth", "Manish", "Ashok",
    "Lakshmi", "Divya", "Swati", "Pallavi", "Nisha", "Shreya", "Tanvi",
]
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Kumar", "Singh", "Patel", "Reddy", "Rao",
    "Iyer", "Nair", "Menon", "Das", "Chatterjee", "Mukherjee", "Bose",
    "Agarwal", "Jain", "Bansal", "Malhotra", "Kapoor", "Chopra", "Mehta",
    "Shah", "Desai", "Pillai", "Krishnan", "Subramaniam", "Naidu", "Yadav",
    "Chauhan", "Rathore", "Choudhary", "Bhat", "Joshi", "Trivedi",
]

MERCHANT_NAME_PREFIXES = [
    "Metro", "Prime", "Nova", "Urban", "Swift", "Bharat", "Digital", "Royal",
    "Coastal", "Golden", "Silver", "Bright", "Rapid", "Grand", "Central",
    "National", "Elite", "Modern", "Classic", "Fresh",
]
MERCHANT_NAME_SUFFIXES = [
    "Mart", "Store", "Bazaar", "Traders", "Enterprises", "Hub", "Point",
    "Retail", "Ventures", "Solutions", "Services", "Corner", "Emporium",
    "Junction", "House", "Collective",
]
