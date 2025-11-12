"""
Advanced Locust Load Test for Joordaroo.com
Includes more realistic scenarios and helper functions
"""

from locust import HttpUser, task, between, SequentialTaskSet, events
import random
import time
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Real product categories (IDs that work on joordaroo.com)
PRODUCT_CATEGORIES = [
    "62",
    "26",
    "vitamins-and-mineral",
    "beauty/-hair-care"
]

# Real product items (ID/slug pairs that work on joordaroo.com)
PRODUCT_ITEMS = [
    "/item/1845/Deep_Sense_Tropical_Fruits_Liquid_Hand_Wash",
    "/item/1877/Bionorica_Canephron_Tablet"
]

# Real brand IDs (that work on joordaroo.com)
BRAND_IDS = ["18", "21", "17"]

# Popular search terms for pharmacy
SEARCH_TERMS = [
    "vitamin d",
    "omega 3",
    "protein powder",
    "paracetamol",
    "ibuprofen",
    "vitamin c",
    "zinc",
    "multivitamin",
    "probiotics",
    "calcium",
    "iron supplement",
    "face cream",
    "sunscreen",
    "pain relief",
    "corona"
]


class RealisticBrowsingUser(HttpUser):
    """
    More realistic browsing behavior based on e-commerce analytics
    """
    
    host = "https://joordaroo.com"
    wait_time = between(3, 10)
    weight = 6
    
    def on_start(self):
        """User lands on site"""
        logger.info("New browsing user started")
        self.client.get("/", name="Homepage")
        time.sleep(random.uniform(1, 3))  # Initial page load time
    
    @task(20)
    def browse_homepage(self):
        """Most users spend time on homepage"""
        response = self.client.get("/", name="Homepage")
        
        # Check if homepage loaded successfully
        if response.status_code == 200:
            logger.debug("Homepage loaded successfully")
        else:
            logger.warning(f"Homepage failed: {response.status_code}")
    
    @task(15)
    def browse_category(self):
        """Browse product categories"""
        category = random.choice(PRODUCT_CATEGORIES)
        page = random.randint(1, 5)
        
        # Simulate pagination
        self.client.get(
            f"/category/{category}?page={page}",
            name="/category/[name]"
        )
    
    @task(12)
    def view_product_details(self):
        """View product details - high engagement"""
        product_url = random.choice(PRODUCT_ITEMS)

        response = self.client.get(
            product_url,
            name="/item/[id]/[slug]"
        )

        # Realistic behavior: spend more time on product page
        time.sleep(random.uniform(2, 5))
    
    @task(10)
    def search_products(self):
        """User searches for products"""
        search_term = random.choice(SEARCH_TERMS)

        self.client.get(
            f"/search/index?q={search_term}",
            name="/search/index?q=[term]"
        )

        # User might refine search
        if random.random() < 0.2:
            time.sleep(1)
            refined_term = search_term + " best"
            self.client.get(
                f"/search/index?q={refined_term}",
                name="/search/index?q=[refined]"
            )
    
    @task(5)
    def view_deals(self):
        """Check deals and promotions"""
        self.client.get("/deals", name="Deals Page")
    
    @task(3)
    def view_info_pages(self):
        """View informational pages"""
        pages = ["/about", "/contact", "/faq", "/shipping", "/returns"]
        page = random.choice(pages)
        self.client.get(page, name="Info Pages")


class RealisticShoppingJourney(SequentialTaskSet):
    """
    Complete realistic shopping journey with cart interactions
    """
    
    def on_start(self):
        logger.info("New shopping journey started")
        self.cart_items = []
    
    @task
    def step1_land_homepage(self):
        """Step 1: Land on homepage"""
        self.client.get("/", name="Journey: Homepage")
        self.wait()
    
    @task
    def step2_search_or_browse(self):
        """Step 2: Search or browse"""
        if random.random() < 0.6:
            # 60% of users search
            term = random.choice(SEARCH_TERMS)
            self.client.get(
                f"/search/index?q={term}",
                name="Journey: Search"
            )
        else:
            # 40% browse categories
            category = random.choice(PRODUCT_CATEGORIES)
            self.client.get(
                f"/category/{category}",
                name="Journey: Browse Category"
            )

        self.wait()
    
    @task
    def step3_view_first_product(self):
        """Step 3: View first product"""
        self.first_product_url = random.choice(PRODUCT_ITEMS)

        self.client.get(
            self.first_product_url,
            name="Journey: First Product"
        )

        # Spend time reading description
        time.sleep(random.uniform(3, 7))
        self.wait()
    
    @task
    def step4_add_first_to_cart(self):
        """Step 4: Add first product to cart"""
        quantity = random.randint(1, 2)

        response = self.client.post(
            "/api/cart/add",
            json={
                "productUrl": self.first_product_url,
                "quantity": quantity
            },
            name="Journey: Add to Cart (1st)"
        )

        if response.status_code in [200, 201]:
            self.cart_items.append(self.first_product_url)
            logger.info(f"Added product {self.first_product_url} to cart")

        self.wait()
    
    @task
    def step5_continue_shopping(self):
        """Step 5: Continue shopping (50% of users)"""
        if random.random() < 0.5:
            # View another product
            product_url = random.choice(PRODUCT_ITEMS)
            self.client.get(
                product_url,
                name="Journey: Second Product"
            )

            # Maybe add it too (30% chance)
            if random.random() < 0.3:
                self.client.post(
                    "/api/cart/add",
                    json={"productUrl": product_url, "quantity": 1},
                    name="Journey: Add to Cart (2nd)"
                )
                self.cart_items.append(product_url)

        self.wait()
    
    @task
    def step6_view_cart(self):
        """Step 6: View cart"""
        self.client.get("/cart", name="Journey: View Cart")
        
        # User reviews cart
        time.sleep(random.uniform(2, 5))
        self.wait()
    
    @task
    def step7_maybe_update_cart(self):
        """Step 7: Maybe update cart (quantity changes or removals)"""
        if random.random() < 0.3 and len(self.cart_items) > 0:
            # Update quantity
            product_url = random.choice(self.cart_items)
            self.client.patch(
                "/api/cart/update",
                json={"productUrl": product_url, "quantity": random.randint(1, 3)},
                name="Journey: Update Cart"
            )

        self.wait()
    
    @task
    def step8_proceed_or_abandon(self):
        """Step 8: Proceed to checkout or abandon (realistic 30% checkout rate)"""
        if random.random() < 0.3:
            # Proceed to checkout
            self.client.get("/checkout", name="Journey: Checkout")
            
            # View checkout page
            time.sleep(random.uniform(2, 4))
            
            # Some users complete checkout (60% of those who reach here)
            if random.random() < 0.6:
                self.client.get("/checkout/payment", name="Journey: Payment")
                logger.info(f"User completed checkout with {len(self.cart_items)} items")
        else:
            # Cart abandonment
            logger.info("User abandoned cart")
        
        # End journey
        self.interrupt()


class RealisticShoppingUser(HttpUser):
    """
    Shopping users with realistic behavior
    """
    host = "https://joordaroo.com"
    wait_time = between(4, 12)
    weight = 3
    tasks = [RealisticShoppingJourney]


class MobileUserRealistic(HttpUser):
    """
    Mobile users with realistic patterns
    """
    
    host = "https://joordaroo.com"
    wait_time = between(1, 5)
    weight = 1
    
    def on_start(self):
        """Mobile user with mobile user agent"""
        self.mobile_ua = (
            "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) "
            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1"
        )
        
        response = self.client.get(
            "/",
            headers={"User-Agent": self.mobile_ua},
            name="Mobile: Homepage"
        )
        logger.info("Mobile user started")
    
    @task(15)
    def mobile_quick_browse(self):
        """Mobile users browse quickly"""
        self.client.get(
            "/",
            headers={"User-Agent": self.mobile_ua},
            name="Mobile: Homepage"
        )
    
    @task(10)
    def mobile_search(self):
        """Mobile search"""
        term = random.choice(SEARCH_TERMS[:5])  # Limited keywords on mobile
        self.client.get(
            f"/search/index?q={term}",
            headers={"User-Agent": self.mobile_ua},
            name="Mobile: Search"
        )

    @task(8)
    def mobile_product_view(self):
        """Quick product views on mobile"""
        product_url = random.choice(PRODUCT_ITEMS)
        self.client.get(
            product_url,
            headers={"User-Agent": self.mobile_ua},
            name="Mobile: Product"
        )
    
    @task(3)
    def mobile_category(self):
        """Category browsing on mobile"""
        category = random.choice(PRODUCT_CATEGORIES[:5])
        self.client.get(
            f"/category/{category}",
            headers={"User-Agent": self.mobile_ua},
            name="Mobile: Category"
        )


# Event listeners for tracking
@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when test starts"""
    logger.info("=" * 60)
    logger.info("🏥 Joordaroo Load Test Started")
    logger.info("=" * 60)
    logger.info(f"Target Host: {environment.host}")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when test stops"""
    logger.info("=" * 60)
    logger.info("🏁 Joordaroo Load Test Completed")
    logger.info("=" * 60)
    
    # Print summary
    stats = environment.stats
    logger.info(f"Total Requests: {stats.total.num_requests}")
    logger.info(f"Total Failures: {stats.total.num_failures}")
    logger.info(f"Average Response Time: {stats.total.avg_response_time:.2f}ms")
    logger.info(f"Max Response Time: {stats.total.max_response_time:.2f}ms")
    logger.info(f"Requests/sec: {stats.total.total_rps:.2f}")


# Uncomment below for request-level logging (very verbose)
# @events.request.add_listener
# def on_request(request_type, name, response_time, response_length, exception, **kwargs):
#     if exception:
#         logger.error(f"Request Failed: {name} - {exception}")
