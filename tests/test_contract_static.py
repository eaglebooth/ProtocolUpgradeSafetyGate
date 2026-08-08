import ast
from pathlib import Path


SOURCE = Path("contracts/ProtocolUpgradeSafetyGate.py").read_text(encoding="utf-8")


def test_deploy_header_and_ascii():
    lines = SOURCE.splitlines()
    assert lines[:3] == [
        "# v0.2.16",
        '# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }',
        "from genlayer import *",
    ]
    assert all(ord(character) < 128 for character in SOURCE)
    ast.parse(SOURCE)


def test_semantic_consensus_and_supporting_record_guards():
    assert "gl.vm.run_nondet_unsafe(leader_fn, validator_fn)" in SOURCE
    assert "_signature(leader) == _signature(validator)" in SOURCE
    assert "def _supporting_data_is_consistent" in SOURCE
    assert "len(metadata) != len(artifacts)" in SOURCE
    assert "stored_breaking == breaking and stored_affected == len(affected)" in SOURCE


def test_public_surface_is_standalone_and_nonpayable():
    for method in ["create_upgrade", "replace_bundle", "evaluate", "get_upgrade", "get_artifact", "get_diagnostic", "get_migration", "get_count"]:
        assert "def " + method + "(" in SOURCE
    assert "payable" not in SOURCE.lower()
    assert "transfer" not in SOURCE.lower()
