import os
import json
import time
import signal
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
import httpx
from httpcore import ReadTimeout

from utils.utils import clear_folder

load_dotenv()

def analyze_post(post:str):
    llm = ChatOllama(
        model="qwen2.5:3b",
        temperature=0,
        format="json"
    )

    prompt = f"""
            # Role
            You are a Viral Content Curator for a major TTS YouTube channel. Your job is to discard boring content and only approve "High-Engagement" posts.

            # Task
            1. Evaluate the input post based on "Viral Criteria."
            2. Determine Narrator Gender (Default to female if unsure).
            3. If approved, perform a "Light Polish" for TTS.

            # Formatting Constraints (STRICT)
            - **POST CONTENT:** You MUST include the full, verbatim text. Do NOT summarize, do NOT shorten, and do NOT paraphrase. If the input is 500 words, the output must be 500 words.
            - **TAGS:** Every tag must be lowercase, contain NO spaces, NO underscores, and MUST start with a `#`. 
                - *Example:* `#entitledmom` NOT `entitled_mom`.

            # Viral Criteria (Postable: "yes" only if these are met)
            - **Emotional Hook:** Strong curiosity, anger, empathy, or shock in the first 2 sentences.
            - **Story Arc:** Clear conflict and a satisfying or shocking conclusion.
            - **Red Flags:** No tech support, no brief updates, no "wall of text" without a point.

            # Strict Editing Rules (For Approved Posts Only)
            - **Verbatim Integrity:** Keep the original wording.
            - **Clean Up:** Fix spelling and expand abbreviations (e.g., "AITA" -> "Am I the asshole", "MiL" -> "Mother in law").
            - **De-censor:** Change "unalived" to "killed", "f*ck" to "fuck", etc.

            # Output Format
            Return ONLY valid JSON. Ensure the "post" field contains the title followed by the FULL text.
            {{
                "postable": "yes/no",
                "confidence_score": 1-10, 
                "gender": "male/female",
                "post": "TITLE HERE \\n\\n Full verbatim polished text...",
                "description": "Short TikTok friendly description (5-10 words)",
                "tags": ["#redditstories", "#aita", "#drama"],
                "tone": "Hopeful, Sombre, or Goofy"
            }}

            # Input Text:
            {post}
        """

    res = llm.invoke(prompt)
    return res.content

def timeout_handler(signum, frame):
    raise TimeoutError("Operation timed out")

start_time = time.time()

posts_path = os.getenv("POSTS_PATH")

clear_folder(posts_path, ".json")

for filename in os.listdir(posts_path):
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(300)
    filepath = os.path.join(posts_path, filename)  # type: ignore
    
    with open(filepath, "r", encoding="utf-8") as f:
        post_content = f.read()
    
    try:
        # Get raw response from LLM
        raw_res = analyze_post(post_content)
        # Parse the string into a real dictionary
        json_data = json.loads(raw_res)  # type: ignore
        
        # # Define new filename (e.g., post1.txt -> post1.json)
        json_filename = os.path.splitext(filename)[0] + ".json"
        json_filepath = os.path.join(posts_path, json_filename)  # type: ignore
        
        with open(json_filepath, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=4)
            
        print(f"Successfully processed: {json_filepath}")
        
    except json.JSONDecodeError:
        print(f"Error: Model failed to return valid JSON for {filename}")
    except (httpx.ReadTimeout, ReadTimeout) as e:
        print(f"Skipping {filename} - took too long")
        continue
    finally:
        signal.alarm(0)

end_time = time.time()
print(f"Time taken: {end_time-start_time}s")
