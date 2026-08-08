import json
import pytest

pytest.importorskip("gltest")
import gltest.direct.loader as direct_loader


CONTRACT_PATH = "contracts/ProtocolUpgradeSafetyGate.py"
CID_A = "Qm" + ("a" * 44)
CID_B = "Qm" + ("b" * 44)
TEXT = "The interface supports calls with unchanged arguments and stable return values. " * 3


@pytest.fixture(autouse=True)
def _fd0_workaround(monkeypatch):
    original = direct_loader._inject_message_to_fd0
    def inject(vm):
        try:
            original(vm)
        except PermissionError:
            pass
    monkeypatch.setattr(direct_loader, "_inject_message_to_fd0", inject)


def _address(value):
    return "0x" + value.hex() if isinstance(value, bytes) else str(getattr(value, "as_hex", value))


def _artifacts():
    return json.dumps([
        {"artifact_key": "ABI_OLD", "artifact_type": "OLD_INTERFACE", "kind": "IPFS", "immutable_id": CID_A, "primary_url": "https://one.example/ipfs/" + CID_A, "fallback_url": "https://two.example/ipfs/" + CID_A},
        {"artifact_key": "ABI_NEW", "artifact_type": "NEW_INTERFACE", "kind": "IPFS", "immutable_id": CID_B, "primary_url": "https://one.example/ipfs/" + CID_B, "fallback_url": "https://two.example/ipfs/" + CID_B},
    ], sort_keys=True)


def _deploy(vm, deploy, owner, reviewer):
    vm.check_pickling = True
    vm.strict_mocks = True
    vm.sender = owner
    contract = deploy(CONTRACT_PATH)
    assert contract.create_upgrade(_address(reviewer), "Vault upgrade v2", "Assess ABI compatibility, authorization changes, state migration, and integration impact.", json.dumps(["VAULT_ADAPTER", "KEEPER"]), _artifacts()) == "0"
    return contract


def _mock(vm, result, body=TEXT):
    vm.mock_web(r".*", {"status": 200, "body": body})
    vm.mock_llm(r".*", json.dumps(result))


def _safe():
    return {"verdict": "SAFE", "direction": "COMPATIBLE", "break_categories": [], "migration_categories": [], "breaking_diagnostic_count": 0, "affected_integration_count": 0, "diagnostics": [], "migrations": [], "rationale": "No semantic integration break."}


def _breaking():
    return {"verdict": "BREAKING_CHANGE", "direction": "BREAKING", "break_categories": ["FUNCTION_REMOVAL"], "migration_categories": [], "breaking_diagnostic_count": 1, "affected_integration_count": 1, "diagnostics": [{"diagnostic_key": "D1", "integration_key": "VAULT_ADAPTER", "category": "FUNCTION_REMOVAL", "severity": "BREAKING", "finding": "The withdraw entrypoint is removed.", "contributed": True}], "migrations": [], "rationale": "Adapter calls a removed entrypoint."}


def _migration():
    return {"verdict": "SAFE_WITH_MIGRATIONS", "direction": "MIGRATION_REQUIRED", "break_categories": [], "migration_categories": ["SELECTOR_UPDATE"], "breaking_diagnostic_count": 0, "affected_integration_count": 1, "diagnostics": [], "migrations": [{"migration_key": "M1", "category": "SELECTOR_UPDATE", "integrations": ["VAULT_ADAPTER"], "requirement": "Update the adapter selector before activation.", "material": True}], "rationale": "Migration makes the adapter compatible."}


@pytest.mark.parametrize(("payload", "verdict"), [
    (_safe(), "SAFE"),
    (_breaking(), "BREAKING_CHANGE"),
    (_migration(), "SAFE_WITH_MIGRATIONS"),
])
def test_direct_semantic_verdicts(direct_vm, direct_deploy, direct_owner, direct_alice, payload, verdict):
    contract = _deploy(direct_vm, direct_deploy, direct_owner, direct_alice)
    _mock(direct_vm, payload)
    direct_vm.sender = direct_alice
    contract.evaluate("0")
    assert json.loads(contract.get_upgrade("0"))["verdict"] == verdict


def test_unavailable_uses_source_counter_not_affected_count(direct_vm, direct_deploy, direct_owner, direct_alice):
    contract = _deploy(direct_vm, direct_deploy, direct_owner, direct_alice)
    direct_vm.mock_web(r".*", {"status": 404, "body": "missing"})
    direct_vm.sender = direct_alice
    contract.evaluate("0")
    result = json.loads(contract.get_upgrade("0"))
    assert result["status"] == "ENGINEERING_REVIEW_REQUIRED"
    assert result["unavailable_count"] == 2
    assert result["affected_integration_count"] == 0
    assert result["breaking_diagnostic_count"] == 0


def test_rejects_contradictory_aggregate(direct_vm, direct_deploy, direct_owner, direct_alice):
    contract = _deploy(direct_vm, direct_deploy, direct_owner, direct_alice)
    payload = _breaking()
    payload["affected_integration_count"] = 0
    _mock(direct_vm, payload)
    direct_vm.sender = direct_alice
    with pytest.raises(Exception, match="INCONSISTENT_JURY_RESULT"):
        contract.evaluate("0")
