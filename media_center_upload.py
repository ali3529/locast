from locust import HttpUser, TaskSet, task, between
import os

class MediaUploadTaskSet(TaskSet):

    @task
    def upload_media(self):
        # Path to the file to be uploaded (use the correct path inside the container)
        file_path = "/mnt/locust/image.jpg"
        # Ensure the file exists
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return

        with open(file_path, 'rb') as media_file:
            files = {
                'media': media_file,
            }
            # Endpoint URL parameters
            params = {
                'keepRealName': 'false',
                'keepFileExtension': 'true'
            }
            # Perform the POST request
            self.client.post('/platform/medias', files=files, params=params)

class MediaUploadUser(HttpUser):
    tasks = [MediaUploadTaskSet]
    wait_time = between(1, 5)  # Simulate a wait time between 1 and 5 seconds between tasks
    host = "https://gateway.demo.jdro.ir"  # Set the base URL of the target system
