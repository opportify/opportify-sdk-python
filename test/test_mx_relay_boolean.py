# coding: utf-8

"""
Regression tests for `emailDNS.mxRelay`.

The API returns a boolean. The models used to require a string, so every email
and fraud analysis with email details raised a pydantic ValidationError.
Responses go through the real client: only the HTTP call is replaced.
"""

import json
import unittest
from unittest.mock import patch

import urllib3

import fraud_intel_client.rest
import openapi_client.rest
from opportify_sdk import EmailInsights, FraudProtection


def email_result(mx_relay: bool, category: str) -> dict:
    """An Email Insights result with the shape the API returns."""
    return {
        "emailAddress": "jane.doe@example.com",
        "emailProvider": "unknown",
        "emailType": "private",
        "isDeliverable": "yes",
        "isCatchAll": False,
        "isMailboxFull": False,
        "isReachable": True,
        "isFormatValid": True,
        "emailCorrection": "",
        "addressSignals": {
            "tagDetected": False,
            "tagValue": "",
            "normalizedAddress": "jane.doe@example.com",
            "isRoleAddress": False,
            "roleType": "",
            "isNoReply": False,
            "noReplyPattern": "",
        },
        "emailDNS": {
            "mx": ["0 mx1.example.com"],
            "spfValid": True,
            "dkimConfigured": True,
            "dmarcValid": True,
            "mxRelay": mx_relay,
            "mxRelayCategory": category,
        },
    }


def respond_with(rest_module, body: dict):
    """Replace the HTTP call of a generated client with a fixed 200 response."""
    response = rest_module.RESTResponse(
        urllib3.HTTPResponse(
            body=json.dumps(body).encode("utf-8"),
            status=200,
            headers={"Content-Type": "application/json"},
            preload_content=False,
        )
    )
    return patch.object(rest_module.RESTClientObject, "request", return_value=response)


CASES = [(False, ""), (True, "security-gateway")]


class TestMxRelayBoolean(unittest.TestCase):
    """`mxRelay` is a boolean in email and fraud responses."""

    def test_email_insights_analyze(self) -> None:
        for mx_relay, category in CASES:
            with self.subTest(mx_relay=mx_relay):
                with respond_with(openapi_client.rest, email_result(mx_relay, category)):
                    result = EmailInsights("test-key").analyze({"email": "jane.doe@example.com"})
                self.assertIs(result["emailDNS"]["mxRelay"], mx_relay)
                self.assertEqual(result["emailDNS"]["mxRelayCategory"], category)

    def test_fraud_protection_analyze(self) -> None:
        for mx_relay, category in CASES:
            with self.subTest(mx_relay=mx_relay):
                body = {
                    "score": 300,
                    "level": "low",
                    "factors": [],
                    "sources": {"email": email_result(mx_relay, category)},
                }
                with respond_with(fraud_intel_client.rest, body):
                    result = FraudProtection("test-key").analyze_fraud({"email": "jane.doe@example.com"})
                email_dns = result["sources"]["email"]["emailDNS"]
                self.assertIs(email_dns["mxRelay"], mx_relay)
                self.assertEqual(email_dns["mxRelayCategory"], category)


if __name__ == '__main__':
    unittest.main()
