import json

class PubSubClient:
    def publish(self, incidents):
        print("Publishing to Pub/Sub (mock):")
        for inc in incidents:
            print(json.dumps(inc.to_dict(), indent=2))
