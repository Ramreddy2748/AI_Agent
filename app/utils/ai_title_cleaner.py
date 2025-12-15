# app/utils/ai_title_cleaner.py
import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def normalize_title(title: str):
    prompt = f"""
    Clean and normalize this job title so it is professional and standardized.
    Do NOT add new meaning. 
    Input: "{title}"
    Output:"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=20,
        temperature=0.2
    )

    return response.choices[0].message["content"].strip()