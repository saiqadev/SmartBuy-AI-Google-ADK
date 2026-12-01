"""Fictional demo catalogue. Replace with verified provider adapters later."""

PRODUCTS = [
    {"id": "LAP-DEMO-001", "name": "StudyBook 14 (DEMO)", "category": "laptop",
     "brand": "ExampleTech", "price_pkr": 135000,
     "specifications": "14-inch display, 16GB RAM, 512GB SSD, integrated graphics",
     "description": "Fictional demo laptop for study and programming practice.",
     "source": "SmartBuy fictional sample catalogue", "product_url": None,
     "availability": "demo-only"},
    {"id": "LAP-DEMO-002", "name": "CreatorBook 15 (DEMO)", "category": "laptop",
     "brand": "SampleWare", "price_pkr": 178000,
     "specifications": "15.6-inch display, 16GB RAM, 512GB SSD, entry-level dedicated graphics",
     "description": "Fictional demo laptop for comparing higher-budget options.",
     "source": "SmartBuy fictional sample catalogue", "product_url": None,
     "availability": "demo-only"},
    {"id": "PHN-DEMO-001", "name": "Everyday Phone X (DEMO)", "category": "phone",
     "brand": "ExampleMobile", "price_pkr": 52000,
     "specifications": "128GB storage, 8GB RAM, 5000mAh battery",
     "description": "Fictional demo phone for catalogue testing.",
     "source": "SmartBuy fictional sample catalogue", "product_url": None,
     "availability": "demo-only"},
    {"id": "AUD-DEMO-001", "name": "Class Headphones (DEMO)", "category": "headphones",
     "brand": "SampleSound", "price_pkr": 9500,
     "specifications": "Wired, over-ear, built-in microphone",
     "description": "Fictional demo headphones for online classes.",
     "source": "SmartBuy fictional sample catalogue", "product_url": None,
     "availability": "demo-only"},
]

def search_products(query: str, max_price_pkr: int | None = None) -> list[dict]:
    """Search fictional demo products by keyword and optional PKR ceiling."""
    words = [w.lower() for w in query.split() if len(w) > 2]
    results = []
    for p in PRODUCTS:
        haystack = " ".join([p["name"], p["category"], p["brand"],
                             p["specifications"], p["description"]]).lower()
        if words and not any(word in haystack for word in words):
            continue
        if max_price_pkr is not None and p["price_pkr"] > max_price_pkr:
            continue
        results.append(p)
    return results

def get_product_details(product_id: str) -> dict | None:
    """Return one product by its demo catalogue ID."""
    return next((p for p in PRODUCTS if p["id"] == product_id), None)

def compare_products(product_ids: list[str]) -> list[dict]:
    """Return known demo products sorted by price."""
    return sorted([p for p in PRODUCTS if p["id"] in product_ids],
                  key=lambda p: p["price_pkr"])
