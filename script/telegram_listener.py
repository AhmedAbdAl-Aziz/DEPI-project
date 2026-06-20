from telethon import TelegramClient, events
from mongo_test import save_cve
import re

api_id = 
api_hash = ""

client = TelegramClient("session_name", api_id, api_hash)

channel_username = "CVEDetector"

# Regex Pattern
cve_pattern = r"CVE-\d{4}-\d+"

# =========================
# OLD MESSAGES
# =========================
async def fetch_old_messages():
    print("\n========== OLD MESSAGES ==========\n")

    messages = await client.get_messages(channel_username, limit=10)

    for msg in messages:
        if not msg.message:
            continue

        message = msg.message

        print("\n[OLD MESSAGE]")
        print(message)
        # Extract CVEs
        cves = re.findall(cve_pattern, message)

        if cves:
            print("\n[EXTRACTED CVEs]")
            for cve in cves:
                print(cve)

            
                save_cve(cve_id=cve, description=message)


# =========================
# NEW REAL-TIME MESSAGES
# =========================
@client.on(events.NewMessage(chats=channel_username))
async def handler(event):
    message = event.message.message

    print("\n========== NEW MESSAGE ==========")
    print(message)

    # Extract CVEs
    cves = re.findall(cve_pattern, message)

    if cves:
        print("\n[EXTRACTED CVEs]")
        for cve in cves:
            print(cve)

            save_cve(cve_id=cve, description=message)


# =========================
# MAIN
# =========================
async def main():
    await fetch_old_messages()

    print(f"\nMonitoring NEW messages from: {channel_username}")
    print("Waiting for new CVEs...\n")


with client:
    client.loop.run_until_complete(main())
    client.run_until_disconnected()