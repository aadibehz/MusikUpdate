"""
WhatsApp delivery via Twilio.

Sends the formatted newsletter to your WhatsApp number.
"""

from config.settings import (
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_WHATSAPP_FROM,
    YOUR_WHATSAPP_NUMBER,
)


def send_message(body: str) -> dict:
    """
    Send a WhatsApp message via Twilio.

    Returns the message SID and status on success, or error details on failure.
    """
    if not all([TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, YOUR_WHATSAPP_NUMBER]):
        print("[WhatsApp] Twilio not configured. Printing newsletter to console:\n")
        print(body)
        return {"status": "printed_to_console", "reason": "twilio_not_configured"}

    from twilio.rest import Client

    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

    # WhatsApp has a 1600 char limit per message — split if needed
    chunks = _split_message(body, max_len=1500)
    results = []

    for chunk in chunks:
        message = client.messages.create(
            from_=TWILIO_WHATSAPP_FROM,
            body=chunk,
            to=YOUR_WHATSAPP_NUMBER,
        )
        results.append({"sid": message.sid, "status": message.status})

    return {"status": "sent", "messages": results}


def _split_message(text: str, max_len: int = 1500) -> list[str]:
    """Split a long message into chunks at line boundaries."""
    if len(text) <= max_len:
        return [text]

    chunks = []
    current = ""

    for line in text.split("\n"):
        if len(current) + len(line) + 1 > max_len:
            chunks.append(current.strip())
            current = line + "\n"
        else:
            current += line + "\n"

    if current.strip():
        chunks.append(current.strip())

    return chunks
