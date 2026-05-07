import requests
import os

class UnifiedNotifier:
    def __init__(self):
        # Load credentials from environment variables (GitHub Secrets)
        self.discord_url = os.getenv("DISCORD_WEBHOOK_URL")
        self.pushover_user = os.getenv("PUSHOVER_USER_KEY")
        self.pushover_token = os.getenv("PUSHOVER_API_TOKEN")
        self.ntfy_topic = os.getenv("NTFY_TOPIC") # e.g., 'my_private_trading_signals'
        self.slack_url = os.getenv("SLACK_WEBHOOK_URL")

    def send_discord(self, message):
        if self.discord_url:
            payload = {"content": f"📈 **Trading Alert**\n{message}"}
            requests.post(self.discord_url, json=payload)

    def send_pushover(self, message):
        if self.pushover_user and self.pushover_token:
            payload = {
                "token": self.pushover_token,
                "user": self.pushover_user,
                "message": message,
                "title": "Trade Signal",
                "priority": 1 # High priority
            }
            requests.post("https://api.pushover.net/1/messages.json", data=payload)

    def send_ntfy(self, message):
        if self.ntfy_topic:
            requests.post(f"https://ntfy.sh/{self.ntfy_topic}", 
                          data=message.encode('utf-8'),
                          headers={"Title": "Stock Alert", "Priority": "high"})

    def send_slack(self, message):
        if self.slack_url:
            payload = {"text": f"*Trading Alert*: {message}"}
            requests.post(self.slack_url, json=payload)

    def broadcast(self, message):
        """Sends the message to every configured platform."""
        self.send_discord(message)
        self.send_pushover(message)
        self.send_ntfy(message)
        self.send_slack(message)

# --- Usage Example ---
if __name__ == "__main__":
    notifier = UnifiedNotifier()
    test_msg = "Test message from Python"
    
    # You can send to one specific app:
    notifier.send_ntfy(test_msg)
    
    # Or send to everything at once:
    # notifier.broadcast(test_msg)