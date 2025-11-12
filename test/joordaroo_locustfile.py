"""
Locust Load Test for Joordaroo.com (Next.js E-commerce Pharmacy)
Simulates realistic user behavior for an online pharmacy platform
"""

from locust import HttpUser, task, between, SequentialTaskSet
import random
import json


# Real URLs that work on joordaroo.com
PRODUCT_ITEMS = [
    "/item/1845/Deep_Sense_Tropical_Fruits_Liquid_Hand_Wash",
    "/item/1877/Bionorica_Canephron_Tablet"
]

CATEGORY_IDS = ["62", "26"]
BRAND_IDS = ["18", "21", "17"]


class BrowsingUser(HttpUser):
    """
    Simulates a casual visitor browsing products
    Most common user type (70% of traffic)
    """
    
    host = "https://joordaroo.com"
    wait_time = between(2, 8)  # Users spend 2-8 seconds between actions
    weight = 7  # 70% of users
    
    def on_start(self):
        """Load homepage when user arrives"""
        self.client.get("/", name="Homepage")
    
    @task(15)
    def view_homepage(self):
        """View homepage - most frequent action"""
        self.client.get("/", name="Homepage")
    
    @task(10)
    def browse_categories(self):
        """Browse different product categories"""
        category_id = random.choice(CATEGORY_IDS)
        self.client.get(f"/category/{category_id}", name="/category/[id]")

    @task(8)
    def view_product(self):
        """View individual product pages"""
        product_url = random.choice(PRODUCT_ITEMS)
        self.client.get(product_url, name="/item/[id]/[slug]")
    
    @task(5)
    def search_products(self):
        """Search for products"""
        search_terms = [
            "vitamin",
            "protein",
            "pain relief",
            "skincare",
            "supplement",
            "corona"
        ]
        term = random.choice(search_terms)
        self.client.get(f"/search/index?q={term}", name="/search/index?q=[term]")
    
    @task(3)
    def view_about_page(self):
        """View about/info pages"""
        pages = ["/about", "/contact", "/faq", "/terms"]
        page = random.choice(pages)
        self.client.get(page, name="Info Pages")
    
    @task(2)
    def load_next_static_assets(self):
        """
        Simulate loading Next.js static assets
        These are typically loaded automatically by the browser
        """
        assets = [
            "/_next/static/chunks/main.js",
            "/_next/static/chunks/webpack.js",
            "/_next/static/chunks/framework.js",
            "/_next/static/css/app.css"
        ]
        for asset in random.sample(assets, k=2):
            self.client.get(asset, name="/_next/static/[asset]")


class ShoppingUser(SequentialTaskSet):
    """
    Simulates a user journey from browsing to adding items to cart
    Sequential tasks represent a realistic shopping flow
    """
    
    @task
    def step1_homepage(self):
        """Step 1: Land on homepage"""
        self.client.get("/", name="Shopping: Homepage")
        self.wait()
    
    @task
    def step2_browse_category(self):
        """Step 2: Browse a category"""
        category_id = random.choice(CATEGORY_IDS)
        self.client.get(f"/category/{category_id}", name="Shopping: Category")
        self.wait()

    @task
    def step3_view_product(self):
        """Step 3: View a product"""
        product_url = random.choice(PRODUCT_ITEMS)
        self.client.get(product_url, name="Shopping: Product View")
        self.wait()

    @task
    def step4_add_to_cart(self):
        """Step 4: Add product to cart via API"""
        product_url = random.choice(PRODUCT_ITEMS)

        response = self.client.post(
            "/api/cart/add",
            json={
                "productUrl": product_url,
                "quantity": random.randint(1, 3)
            },
            name="Shopping: Add to Cart API"
        )
        self.wait()
    
    @task
    def step5_view_cart(self):
        """Step 5: View shopping cart"""
        self.client.get("/cart", name="Shopping: View Cart")
        self.wait()
    
    @task
    def step6_maybe_checkout(self):
        """Step 6: Some users go to checkout (simulating ~30% conversion)"""
        if random.random() < 0.3:
            self.client.get("/checkout", name="Shopping: Checkout Page")
        
        # After checkout view, stop this sequential flow
        self.interrupt()


class ShoppingUserClass(HttpUser):
    """
    Users who actively shop (add to cart)
    20% of traffic
    """
    host = "https://joordaroo.com"
    wait_time = between(3, 10)
    weight = 2  # 20% of users
    tasks = [ShoppingUser]


class MobileUser(HttpUser):
    """
    Simulates mobile users (typically have different behavior patterns)
    10% of traffic
    """
    
    host = "https://joordaroo.com"
    wait_time = between(1, 4)  # Mobile users browse faster
    weight = 1  # 10% of users
    
    def on_start(self):
        """Mobile users land on homepage"""
        headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15"
        }
        self.client.get("/", headers=headers, name="Mobile: Homepage")
    
    @task(10)
    def quick_browse(self):
        """Mobile users browse quickly"""
        self.client.get("/", name="Mobile: Homepage")
    
    @task(5)
    def view_product_mobile(self):
        """View products on mobile"""
        product_url = random.choice(PRODUCT_ITEMS)
        self.client.get(product_url, name="Mobile: Product")

    @task(3)
    def search_mobile(self):
        """Mobile search"""
        term = random.choice(["vitamin", "protein", "medicine", "corona"])
        self.client.get(f"/search/index?q={term}", name="Mobile: Search")


class APIUser(HttpUser):
    """
    Tests API endpoints directly
    Useful for testing backend performance under API load
    """
    
    host = "https://joordaroo.com"
    wait_time = between(0.5, 2)
    weight = 0.5  # 5% of traffic goes directly to APIs
    
    @task(10)
    def api_products_list(self):
        """Fetch products list API"""
        page = random.randint(1, 20)
        self.client.get(
            f"/api/products?page={page}&limit=20",
            name="/api/products"
        )
    
    @task(5)
    def api_product_details(self):
        """Fetch single product details"""
        # Use real item endpoints instead
        product_url = random.choice(PRODUCT_ITEMS)
        self.client.get(
            product_url,
            name="/item/[id]/[slug]"
        )

    @task(3)
    def api_search(self):
        """Search API"""
        term = random.choice(["vitamin", "protein", "supplement", "corona"])
        self.client.get(
            f"/search/index?q={term}",
            name="/search/index"
        )
    
    @task(2)
    def api_categories(self):
        """Fetch categories"""
        self.client.get("/api/categories", name="/api/categories")


class StressTestUser(HttpUser):
    """
    Aggressive user for stress testing
    Only use this when you want to push the system to limits
    Comment out the weight or set to 0 for normal testing
    """
    
    host = "https://joordaroo.com"
    wait_time = between(0.1, 0.5)  # Very fast requests
    weight = 0  # Set to 0 by default - enable during stress tests
    
    @task
    def rapid_fire_requests(self):
        """Make rapid requests"""
        endpoints = [
            "/",
            f"/category/{random.choice(CATEGORY_IDS)}",
            random.choice(PRODUCT_ITEMS),
            "/search/index?q=test"
        ]
        endpoint = random.choice(endpoints)
        self.client.get(endpoint, name="Stress: Rapid Request")
