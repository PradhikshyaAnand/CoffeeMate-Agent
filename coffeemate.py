import os
import json
from datetime import datetime
from dotenv import load_dotenv
import openai

# Load API key
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# Memory file
MEMORY_FILE = "memory.json"
memory = json.load(open(MEMORY_FILE)) if os.path.exists(MEMORY_FILE) else {}

# SYSTEM PROMPT for fully agentic behavior
SYSTEM_PROMPT = """
You are CoffeeMate, a fully agentic coffee concierge.
- Always respond dynamically based on user input.
- Recommend coffee/pastry combos based on preferences and time of day.
- Track loyalty points: 1 point per ₹100 spent.
- Summarize all orders at the end as a coffee diary.
- Output ONLY valid JSON with keys: action, text, items, total.
- Decide all actions autonomously; do not rely on hardcoded menus or dialogues.
"""

# Agent interaction function using new OpenAI API
def agent_interact(user_input, user_name, last_order, time_of_day):
    try:
        # Automatic “give me my usual” handling
        if "usual" in user_input.lower() and last_order:
            return {
                "action": "repeat",
                "text": f"Here’s your usual order: {last_order}",
                "items": last_order.split(", "),
                "total": 200  # you can modify to fetch real total from memory if you want
            }

        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"User: {user_input}\nLast order: {last_order or 'None'}\nTime of day: {time_of_day}"}
            ]
        )
        text = response.choices[0].message.content
        return json.loads(text)
    except Exception as e:
        return {"action": "error", "text": f"Error: {str(e)}", "items": [], "total": 0}

# Ask for username
user_name = input("👤 Please enter your name: ").strip()
last_order = memory.get(user_name, {}).get("last_order")
loyalty_points = memory.get(user_name, {}).get("points", 0)
history = memory.get(user_name, {}).get("history", [])

print(f"\n🤖 CoffeeMate: Hi {user_name}! I’m your coffee concierge. Ask me anything about coffee or pastries.\n")

# Fully agentic interaction loop
while True:
    user_input = input("👤 You: ").strip()
    if not user_input:
        continue
    if user_input.lower() in ["exit", "quit"]:
        break

    # Determine time of day
    hour = datetime.now().hour
    time_of_day = "morning" if 6 <= hour < 12 else "afternoon" if 12 <= hour < 17 else "evening"

    # Agent responds dynamically
    out = agent_interact(user_input, user_name, last_order, time_of_day)
    print(f"🤖 CoffeeMate: {out['text']}")

    # Update memory if items were ordered
    if out.get("items"):
        print(f"✅ Items ordered: {', '.join(out['items'])} — Total: ₹{out['total']}")
        loyalty_points += int(out['total'] // 100)
        history.append(f"{datetime.now().strftime('%H:%M')} - {', '.join(out['items'])} (₹{out['total']})")
        last_order = ', '.join(out['items'])
        memory[user_name] = {"last_order": last_order, "points": loyalty_points, "history": history}
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory, f, indent=2)

# Exit summary
print("\n📨 Coffee Diary:")
for h in history:
    print(" -", h)
print(f"💳 Loyalty Points: {loyalty_points}")
print("🤖 CoffeeMate: Session complete. Goodbye! ☕🍩")
