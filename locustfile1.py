from locust import HttpUser, task

class MyUser(HttpUser):
    @task
    def my_task(self):
        # Define the URL of your link shortener
        
        # Perform a GET request to the short URL, allowing automatic redirects
        response = self.client.get("/sslc", allow_redirects=False)
        print(response.url)
        
        # Check the response status code
        if response.status_code == 200:
            # The request was successful, but we won't follow the final redirected URL backend
            print("Request successful (followed redirect)")
        elif response.status_code == 301 or response.status_code == 302:
            # A 301 status code indicates a redirect
            print("Received 301 Moved Permanently. Redirect detected.")
            
            # You can also check the 'Location' header to verify where it would redirect to
            redirect_location = response.headers.get('Location', None)
            if redirect_location:
                print(f"Redirect location: {redirect_location}")
        else:
            print(f"Request failed with status code: {response.status_code}")
