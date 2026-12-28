"""The closed Stage 7 campaign record (2026-12-06 to 2026-12-09): fixed hashes of its files and of
the agent it evaluated. The agent was revised after the assessment (DEC-48), so the current code no
longer equals the campaign code. The checks therefore prove two separate things: this record is
intact, and the revised agent matches its own fingerprint (checks/test_post_assessment.py)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAMPAIGN_DIR = ROOT / "results" / "agent_evaluation"
CAMPAIGN_FILES_SHA256 = {
    "agent_results.csv": "66dd6b38fb2598980fa6dbee9d46f67103d9f6cbfd00ba73d81f93c50207f956",
    "agent_results_corrected.csv": "576f5b6518d871f9d3368ae4efeef01ba5b1683c5339454e0c9aae8648a4b703",
    "agent_tests.json": "e7665ff69947df2ef78b409da82768974b54828151265582c2710b4996c82a4a",
    "agent_traces.jsonl": "11fc31c6b087e3a34f653c0c0b2a0d7c66f20ca92f56271624fe82d1636153f1",
    "api_requests.csv": "6846e30b493f20c0d532867b4bae851ab53871c587714139ed87795c330455fc",
    "campaign_log.jsonl": "91a8742441dd5c9cb6197147f88ee8f76e6e37334d6b8527ec32e2da7efed714",
    "evaluation_corrections.json": "a2ebaeaf51e32ad13363110a520d0cb1a4e4534b5e2db03bdcacef90859d7456",
    "final_analysis.json": "4a1c44d935a6e58a3d22b9d1f52bf3f361b41f385fee9ed91cb01b4b7da02760",
    "final_by_question.csv": "99d31602ead4855d06f854551f922c7e31427911a9ecc21a4caa09a5e4504103",
    "final_comparison.csv": "9650ec776875a971eecf8528464191f92e378b296a4e831e2d36d3967dcd699b",
    "final_executions.csv": "04688c0df25a3766619be861f3324b582379edbd34d5613a2bd62ac56b9e63ad",
    "manual_comparison.csv": "7be1275feb5130343fcc6ffc33455f2ceb2f144cf9ad8e5ec51bf0538496a95f",
    "preliminary_comparison.csv": "7c161e72147a1475090ee5c6aca0d52037fedd43a0a68da250cf483fd3775b0c",
    "preliminary_comparison.json": "4bfc3d37ab9b04b4a771b4717a69007c1ccaa1f3b6b575e5b9bc94aad3423606",
    "quota_baseline.jsonl": "06992081d1f8c9b8de0b6925acb6c765f9a69f0934870513f0bd942119059aa0",
}
CAMPAIGN_CODE_SHA256 = {
    "agent.py": "9ef3bb405cb7f5d67b9bcf4d72681a3ab6ce16bf9a6a1f517f18a3aa1d2c99f5",
    "tools.py": "a92b3f9714843c2f893c7a8b13adc48b2f90191d69b407495339fcd11efba959",
    "llm_client.py": "7c5c4f0178505ac1294c50b80b8f39405ee2d98f19fe5999ed1ebeab3bc61c9e",
    "prompts/analysis_agent.txt": "52e4faf9d2cf20588685f291a6deecda9947fae0557863a5a0f3a920edc89c88",
    "train_evaluate.py": "a3c5caf43c66db766dba8916a4d10d5555f423f67e5aa84aa6d1c94866cddac5",
    "app_data.py": "365fcbd1b3a83eabb14e580f58b789935fbe648be53734249c46424d8ee48f13",
}


def assert_campaign_record_intact() -> None:
    """Every campaign file is byte-identical, and the recorded agent hashes are the original ones
    and agree with the hashes stored in every recorded execution."""
    found = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in CAMPAIGN_DIR.iterdir() if p.is_file()}
    assert found == CAMPAIGN_FILES_SHA256
    conf = json.loads((CAMPAIGN_DIR / "agent_tests.json").read_text(encoding="utf-8"))["configuration"]
    assert conf["code_sha256"] == CAMPAIGN_CODE_SHA256
    assert conf["prompt_sha256"] == CAMPAIGN_CODE_SHA256["prompts/analysis_agent.txt"]
    records = [json.loads(x) for x in (CAMPAIGN_DIR / "agent_traces.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [r["execution_id"] for r in records] == [f"E{i:02d}" for i in range(1, 21)]
    for r in records:
        for key in ("prompt_sha256", "settings_sha256", "tool_specs_sha256"):
            assert r["trace"][key] == conf[key], (r["execution_id"], key)
