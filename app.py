from flask import Flask, request, jsonify, render_template
from groq import Groq
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import requests
import os
import json

# ── Load .env file ──
load_dotenv()

app = Flask(__name__)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# ──────────────────────────────────────────────
# STEP 1: SCRAPE
# Why? We need the actual text content of each URL
# requests fetches the raw HTML
# BeautifulSoup parses it and extracts clean text
# ──────────────────────────────────────────────
def scrape_url(url):
    try:
        # Why headers? Some websites block bots
        # Pretending to be a browser bypasses this
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        
        # Why BeautifulSoup? Raw HTML has tons of junk
        # like <div>, <script>, <style> tags
        # BS4 extracts only the readable text
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Remove script and style tags — we don't need them
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()
        
        # Get clean text
        text = soup.get_text(separator=" ", strip=True)
        
        # Why limit to 3000 chars? CONTEXT WINDOW MANAGEMENT
        # AI models have a limit on how much text they can process
        # Sending full pages would hit the token limit and cost more
        # 3000 chars captures the most important content
        return text[:3000]
    
    except Exception as e:
        return f"Could not scrape this URL: {str(e)}"


# ──────────────────────────────────────────────
# STEP 2: MAP — Summarise each URL individually
# Why individually? Because if we sent all URLs
# at once, it would exceed the context window
# This is the MAP step of Map-Reduce
# ──────────────────────────────────────────────
def summarise_url(url, content):
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that summarises web content concisely."
            },
            {
                "role": "user",
                "content": f"""Summarise this webpage content in 2-3 sentences.
                Focus on the main topic and key points.
                
                URL: {url}
                Content: {content}
                
                Return ONLY the summary, nothing else."""
            }
        ],
        max_tokens=200
    )
    return response.choices[0].message.content


# ──────────────────────────────────────────────
# STEP 3: REDUCE — Group all summaries by topic
# Why? This is the most powerful step
# AI looks at ALL summaries together and finds
# patterns to cluster them into topic groups
# This is the REDUCE step of Map-Reduce
# ──────────────────────────────────────────────
def cluster_summaries(summaries):
    # Build a text block of all summaries
    summary_text = ""
    for item in summaries:
        summary_text += f"URL: {item['url']}\nSummary: {item['summary']}\n\n"
    
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are an expert at organising and categorising information."
            },
            {
                "role": "user",
                "content": f"""Here are summaries of multiple webpages.
                Group them by topic/theme into clusters.
                
                {summary_text}
                
                Return ONLY a valid JSON object in this exact format:
                {{
                    "clusters": [
                        {{
                            "topic": "Topic Name",
                            "urls": [
                                {{
                                    "url": "the url",
                                    "summary": "the summary"
                                }}
                            ]
                        }}
                    ]
                }}
                
                Be smart about grouping — similar topics should be together."""
            }
        ],
        max_tokens=2000
    )
    
    # Parse the JSON response
    try:
        raw = response.choices[0].message.content.strip()
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        return json.loads(raw)
    except:
        return {"clusters": [{"topic": "All Tabs", "urls": summaries}]}


# ──────────────────────────────────────────────
# MAIN ROUTE: Orchestrates all 3 steps
# ──────────────────────────────────────────────
@app.route("/process", methods=["POST"])
def process():
    data = request.get_json()
    urls = data.get("urls", [])
    
    if not urls:
        return jsonify({"error": "No URLs provided"}), 400
    
    # Why limit to 10? Scraping too many URLs takes long
    # and could hit API rate limits
    urls = urls[:10]
    
    summaries = []
    
    # MAP STEP: Process each URL one by one
    for url in urls:
        url = url.strip()
        if not url:
            continue
            
        # Skip invalid URLs
        if not url.startswith("http"):
            url = "https://" + url
        
        # Step 1: Scrape the webpage
        content = scrape_url(url)
        
        # Step 2: Summarise it
        summary = summarise_url(url, content)
        
        summaries.append({
            "url": url,
            "summary": summary
        })
    
    if not summaries:
        return jsonify({"error": "Could not process any URLs"}), 400
    
    # REDUCE STEP: Cluster all summaries by topic
    result = cluster_summaries(summaries)
    
    return jsonify(result)


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
