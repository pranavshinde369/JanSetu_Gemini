from ai_engine import get_ai_response

# Simulate a conversation
print("--- TESTING JANSETU BRAIN ---")

# Test 1: User states a problem
user_input_1 = "Mujhe cancer hai aur ilaaj ke liye paise nahi hain."
print(f"\nUser: {user_input_1}")
reply_1 = get_ai_response(user_input_1, [])
print(f"AI: {reply_1}")

# Test 2: User provides missing details (Simulating a follow-up)
# Let's pretend the AI asked for name and age in the previous turn
history = [
    {"role": "user", "content": user_input_1},
    {"role": "assistant", "content": reply_1}
]
user_input_2 = "Mera naam Suresh hai aur meri umar 50 saal hai. District Pune hai."
print(f"\nUser: {user_input_2}")
reply_2 = get_ai_response(user_input_2, history)
print(f"AI: {reply_2}")