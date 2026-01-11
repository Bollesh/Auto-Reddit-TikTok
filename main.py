import asyncio
import os
import time
from dotenv import load_dotenv
import json
from uploader import upload
from tiktok_generator import generate_tiktok

load_dotenv()

async def main():
    posts_path = os.getenv("POSTS_PATH")
    cookies_path = os.getenv("COOKIES_PATH")
    for filename in os.listdir(posts_path):
        if filename.endswith(".json"):
            filepath = os.path.join(posts_path, filename)  # type: ignore
            with open(filepath, "r") as f:
                data = json.load(f)
                try:
                    data["postable"]
                    data["gender"]
                    data["post"]
                    data["description"]
                    data["tags"]
                except:
                    print("JSON in wrong format")
                    continue
            os.remove(filepath)
            if data["postable"] == "no":
                print(f"Skipping post: {filename}")
                continue
            print(f"Generating video for file: {filename}")
            generate_tiktok(data)
            for filename in os.listdir(cookies_path):
                filepath = os.path.join(cookies_path, filename) # type: ignore
                while True:
                    try:
                        await upload(data["description"], data["tags"], filepath)
                        break
                    except:
                        print("uh oh... :(. Trying again in 2 seconds")
                        time.sleep(2)

if __name__ == "__main__":
    asyncio.run(main())