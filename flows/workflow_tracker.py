from datetime import datetime, timezone


class WorkflowTracker:

    def __init__(self, on_event=None):

        self.events = []
        self.on_event = on_event

    def add_event(self, stage, message, status="completed"):

        event = {
            "stage": stage,
            "message": message,
            "status": status,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        self.events.append(event)

        if self.on_event:
            self.on_event(event)

        return event

    def get_events(self):

        return list(self.events)