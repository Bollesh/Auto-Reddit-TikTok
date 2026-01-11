import asyncio
from utils.utils import clear_folder
from utils.post_generator import generate_posts
from utils.url_generator import generate_urls

async def get_posts(subreddit, fil):
    urls = await generate_urls(subreddit, fil)
    print("Got urls!")
    await generate_posts(urls)
    print("Got posts!")
    

if __name__ == "__main__":
    clear_folder("posts/")
    clear_folder("links/")
    subs = ["entitledparents", "TrueOffMyChest", "relationship_advice", "AmItheAsshole", "TwoHotTakes", "MaliciousCompliance"]
    for sub in subs:
        asyncio.run(get_posts(sub, "hot"))


"""
https://www.reddit.com/r/AskReddit/comments/98dms8/what_is_the_juiciest_subreddit_to_binge_read/
"""