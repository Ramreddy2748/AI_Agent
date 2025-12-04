from openai import OpenAI
import os
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def ask_agent(query, jobs):
    context = "\n".join([f"{j['title']} at {j['company']} in {j['location']}" for j in jobs])

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a Field Service Job Intelligence Agent."},
            {"role": "user", "content": f"Jobs:\n{context}\n\nQuery: {query}"}
        ]
    )
    return response.choices[0].message["content"]