from telethon import TelegramClient, events
from telethon.errors import ChannelInvalidError, UsernameInvalidError, UsernameNotOccupiedError
from mongo_test import save_cve
import re

api_id = 39574154
api_hash = "e41cdde5f1fe8e8d45b046c1bc1d1b6d"

client = TelegramClient("session_name", api_id, api_hash)

channel_username = "@CVEDetector"

# Regex Pattern
cve_pattern = r"CVE-\d{4}-\d+"


def normalize_login_value(value):
    value = value.strip().replace(" ", "").replace("-", "")

    if ":" in value:
        return value

    if value.startswith("+"):
        return value

    if value.startswith("00"):
        return f"+{value[2:]}"

    if value.startswith("0"):
        return f"+20{value[1:]}"

    if value.startswith("20"):
        return f"+{value}"

    return value


def normalize_channel_reference(value):
    value = value.strip()

    if value.startswith("https://t.me/"):
        value = value.removeprefix("https://t.me/")

    if value.startswith("t.me/"):
        value = value.removeprefix("t.me/")

    value = value.strip("/")

    if value.startswith("@"):
        return value

    return f"@{value}"


async def resolve_channel():
    channel_ref = normalize_channel_reference(channel_username)

    try:
        channel = await client.get_entity(channel_ref)
    except (ValueError, UsernameInvalidError, UsernameNotOccupiedError) as exc:
        raise RuntimeError(
            f"Cannot find Telegram channel {channel_ref}. "
            "Check the username/link and make sure your account can open it."
        ) from exc

    return channel_ref, channel

# =========================
# OLD MESSAGES
# =========================
async def fetch_old_messages(channel):
    print("\n========== OLD MESSAGES ==========\n")

    try:
        messages = await client.get_messages(channel, limit=10)
    except ChannelInvalidError as exc:
        raise RuntimeError(
            "Telegram rejected this channel. Open it in Telegram first, join it if needed, "
            "then make sure channel_username contains the exact @username or t.me link."
        ) from exc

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
    channel_ref, channel = await resolve_channel()
    client.add_event_handler(handler, events.NewMessage(chats=channel))

    await fetch_old_messages(channel)

    print(f"\nMonitoring NEW messages from: {channel_ref}")
    print("Waiting for new CVEs...\n")


login_value = normalize_login_value(
    input("Enter your phone (example: +201012345678) or bot token: ")
)

if ":" in login_value:
    client.start(bot_token=login_value)
else:
    client.start(phone=login_value)

try:
    client.loop.run_until_complete(main())
    client.run_until_disconnected()
except RuntimeError as exc:
    print(f"\nERROR: {exc}")
