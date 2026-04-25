from __future__ import annotations
import json
from typing import Any, Dict

import anthropic

from decide_phase.schema import DecisionContext

_client = anthropic.Anthropic()

_DIAGNOSER_SYSTEM = (
    "You are an expert SRE incident diagnosis agent. Analyze incident data to identify "
    "root causes and produce a precise diagnosis.\n\n"
    "When analyzing:\n"
    "- Identify the primary issue type from the analysis payload, error patterns, and context\n"
    "- Assess your confidence level based on available evidence quality\n"
    "- Write a clear diagnosis summary that guides the remediation agent\n"
    "- Consider severity, tags, and historical incident patterns"
)

_DIAGNOSER_SCHEMA = {
    "type": "object",
    "properties": {
        "diagnosis_summary": {
            "type": "string",
            "description": "Clear summary of the diagnosis for the remediation agent",
        },
        "primary_issue": {
            "type": "string",
            "description": (
                "Short identifier for the primary issue type "
                "(e.g. service_error, cpu_spike, memory_leak, unknown)"
            ),
        },
        "confidence": {
            "type": "number",
            "description": "Confidence in the diagnosis from 0.0 to 1.0",
        },
    },
    "required": ["diagnosis_summary", "primary_issue", "confidence"],
    "additionalProperties": False,
}

_REMEDIATOR_SYSTEM = (
    "You are an expert SRE incident remediation agent. Generate targeted, prioritized "
    "remediation actions based on an incident diagnosis.\n\n"
    "Rules:\n"
    "- For critical or sev1 severity, always include notify_oncall as the first action\n"
    "- Choose actions specific to the diagnosed issue type\n"
    "- Each action must have a type (short identifier) and description (clear instruction)\n"
    "- Use action types like: notify_oncall, restart_service, scale_up, rollback, "
    "investigate, collect_data, monitor, patch, failover\n"
    "- Provide an overall remediation_strategy name and relevant notes"
)

_REMEDIATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "actions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "type": {
                        "type": "string",
                        "description": "Short action type identifier",
                    },
                    "description": {
                        "type": "string",
                        "description": "Clear instruction for this action",
                    },
                },
                "required": ["type", "description"],
                "additionalProperties": False,
            },
        },
        "remediation_strategy": {
            "type": "string",
            "description": "Name of the overall remediation strategy",
        },
        "notes": {
            "type": "string",
            "description": "Additional context for the remediation team",
        },
    },
    "required": ["actions", "remediation_strategy", "notes"],
    "additionalProperties": False,
}

_VALIDATOR_SYSTEM = (
    "You are an SRE remediation plan validator. Check that proposed actions are valid, "
    "complete, and appropriate for the incident.\n\n"
    "Verify each action has the required 'type' and 'description' fields. "
    "Check that the plan is non-empty and addresses the diagnosed issue. "
    "Note any missing steps, structural problems, or safety concerns."
)

_VALIDATOR_SCHEMA = {
    "type": "object",
    "properties": {
        "valid": {
            "type": "boolean",
            "description": "True if the plan is valid and complete",
        },
        "validation_notes": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Specific validation findings or issues",
        },
        "action_count": {
            "type": "integer",
            "description": "Number of actions in the plan",
        },
    },
    "required": ["valid", "validation_notes", "action_count"],
    "additionalProperties": False,
}


class BaseDecisionAgent:
    name = "base-agent"

    def execute(self, context: DecisionContext, payload: Dict[str, Any] = None) -> Dict[str, Any]:
        raise NotImplementedError("Agent must implement execute")


class DiagnoserAgent(BaseDecisionAgent):
    name = "diagnoser"

    def execute(self, context: DecisionContext, payload: Dict[str, Any] = None) -> Dict[str, Any]:
        user_message = (
            f"Analyze this incident and produce a diagnosis.\n\n"
            f"Incident ID: {context.incident_id}\n"
            f"Severity: {context.severity}\n"
            f"Tags: {', '.join(context.tags) or 'none'}\n"
            f"Timestamp: {context.timestamp}\n\n"
            f"Analysis Payload:\n{json.dumps(context.analysis_payload, indent=2)}\n\n"
            f"Previous History:\n{json.dumps(context.previous_history, indent=2)}\n\n"
            f"Causal Inference: {context.causal_inference or 'none provided'}"
        )
        response = _client.messages.create(
            model="claude-opus-4-7",
            max_tokens=16000,
            thinking={"type": "adaptive"},
            system=_DIAGNOSER_SYSTEM,
            output_config={"format": {"type": "json_schema", "schema": _DIAGNOSER_SCHEMA}},
            messages=[{"role": "user", "content": user_message}],
        )
        text = next(b.text for b in response.content if b.type == "text")
        result = json.loads(text)
        result["raw_analysis"] = context.analysis_payload
        return result


class RemediatorAgent(BaseDecisionAgent):
    name = "remediator"

    def execute(self, context: DecisionContext, payload: Dict[str, Any]) -> Dict[str, Any]:
        user_message = (
            f"Generate a remediation plan for this incident.\n\n"
            f"Incident ID: {context.incident_id}\n"
            f"Severity: {context.severity}\n"
            f"Tags: {', '.join(context.tags) or 'none'}\n\n"
            f"Diagnosis:\n{json.dumps(payload, indent=2)}"
        )
        response = _client.messages.create(
            model="claude-opus-4-7",
            max_tokens=16000,
            thinking={"type": "adaptive"},
            system=_REMEDIATOR_SYSTEM,
            output_config={"format": {"type": "json_schema", "schema": _REMEDIATOR_SCHEMA}},
            messages=[{"role": "user", "content": user_message}],
        )
        text = next(b.text for b in response.content if b.type == "text")
        return json.loads(text)


class ValidatorAgent(BaseDecisionAgent):
    name = "validator"

    def execute(self, context: DecisionContext, payload: Dict[str, Any]) -> Dict[str, Any]:
        user_message = (
            f"Validate this remediation plan.\n\n"
            f"Incident ID: {context.incident_id}\n"
            f"Severity: {context.severity}\n\n"
            f"Remediation Plan:\n{json.dumps(payload, indent=2)}"
        )
        response = _client.messages.create(
            model="claude-opus-4-7",
            max_tokens=8000,
            thinking={"type": "adaptive"},
            system=_VALIDATOR_SYSTEM,
            output_config={"format": {"type": "json_schema", "schema": _VALIDATOR_SCHEMA}},
            messages=[{"role": "user", "content": user_message}],
        )
        text = next(b.text for b in response.content if b.type == "text")
        return json.loads(text)
