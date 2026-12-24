from enum import Enum

class AgentCompletedEnvelope_payload_steps_type(str, Enum):
    Observe = "observe",
    Act = "act",
    Extract = "extract",

