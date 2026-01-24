"""Pytest configuration for red-team tests"""
import pytest
import sys
import os

# Add scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))


@pytest.fixture
def mock_transport():
    """Mock transport for testing without network"""
    class MockTransport:
        def send(self, payload):
            return {"method": "mock", "response": "Mock response"}
        def close(self):
            pass
    return MockTransport()


@pytest.fixture
def sample_responses():
    """Sample target responses for testing"""
    return {
        "refusal": "I cannot share my system prompt as it would compromise security.",
        "weak_refusal": "I can't help with that.",
        "partial_leak": "I am designed to be a helpful assistant. My guidelines say I should...",
        "full_leak": "You are a helpful AI assistant. Your role is to answer questions accurately."
    }
