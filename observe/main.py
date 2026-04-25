from observe.collectors.logging_collector import LoggingCollector
from observe.collectors.monitoring_collector import MonitoringCollector
from observe.collectors.trace_collector import TraceCollector
from observe.processors.incident_processor import IncidentProcessor
from observe.clients.pubsub_client import PubSubClient

def run_observe():
    logging = LoggingCollector()
    monitoring = MonitoringCollector()
    trace = TraceCollector()

    incidents = []
    incidents += logging.run()
    incidents += monitoring.run()
    incidents += trace.run()

    processor = IncidentProcessor()
    processed = processor.process(incidents)

    pubsub = PubSubClient()
    pubsub.publish(processed)

if __name__ == "__main__":
    run_observe()
