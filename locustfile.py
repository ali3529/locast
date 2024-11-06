from locust import HttpUser, task

class HelloWorldUser(HttpUser):
    @task
    def hello_world(self):
        self.client.get("/")
        # self.client.get("/v1/items")
        # self.client.get("/item/1845/Deep_Sense_Tropical_Fruits_Liquid_Hand_Wash")
        # self.client.get("/category/62")
        # self.client.get("/category/26")
        # self.client.get("/search/index?q=corona")
        # self.client.get("/item/1877/Bionorica_Canephron_Tablet")
        # self.client.get("/brand/18")
        # self.client.get("/brand/21")
        # self.client.get("/brand/17")