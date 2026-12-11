import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, "/home/ubuntu/figcheck/src")
sys.path.insert(0, "/home/ubuntu/releaseproof/src")

from regai_mcp.server import handle_request


class TestRegaiMcp(unittest.TestCase):
    def test_initialize_and_list_tools(self):
        init_resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "regai-mcp")
        list_resp = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in list_resp["result"]["tools"]]
        self.assertEqual(names, ["figcheck_verify", "pkgqual_assess", "pkgqual_scan_repo", "releaseproof_collect"])
        prompts_resp = handle_request({"jsonrpc": "2.0", "id": 20, "method": "prompts/list"})
        self.assertEqual(prompts_resp["result"]["prompts"][0]["name"], "eu_ai_act_audit")

    def test_figcheck_verify_call(self):
        resp = handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "figcheck_verify",
                "arguments": {
                    "answer": "Median PFS was 9.4 months [1].",
                    "sources": {"1": "Median PFS was 9.2 months."},
                },
            },
        })
        payload = json.loads(resp["result"]["content"][0]["text"])
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["findings"][0]["kind"], "unsupported")

    def test_releaseproof_collect_call(self):
        resp = handle_request({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "releaseproof_collect",
                "arguments": {"repo": "/home/ubuntu/releaseproof", "release": "v0.1.0", "framework": "eu-ai-act"},
            },
        })
        payload = json.loads(resp["result"]["content"][0]["text"])
        self.assertEqual(payload["framework"], "eu-ai-act")
        self.assertEqual(len(payload["pack_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
