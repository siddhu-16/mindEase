from main.models import Profile, Conversation, Message, MoodLog, CrisisFlag

# --- Profiles ---
print("\n=== Profiles ===")
for profile in Profile.objects.all():
    print(f"ID: {profile.id}, User: {profile.user.username}, Type: {profile.user_type}, Specialization: {profile.specialization}")

# --- Conversations ---
print("\n=== Conversations ===")
for conv in Conversation.objects.all():
    print(f"ID: {conv.id}, User: {conv.user.username if conv.user else 'Anonymous'}, Started At: {conv.started_at}")

# --- Messages ---
print("\n=== Messages ===")
for msg in Message.objects.all():
    print(f"Conversation ID: {msg.conversation.id}, Sender: {msg.sender}, Text: {msg.text}, Created At: {msg.created_at}")

# --- Mood Logs ---
print("\n=== Mood Logs ===")
for log in MoodLog.objects.all():
    print(f"User: {log.user.username}, Mood: {log.mood_level}, Notes: {log.notes}, Created At: {log.created_at}")

# --- Crisis Flags ---
print("\n=== Crisis Flags ===")
for flag in CrisisFlag.objects.all():
    print(f"User: {flag.user.username}, Risk: {flag.risk_level}, Trigger: {flag.triggered_by}, Action: {flag.action_taken}, Time: {flag.timestamp}")
