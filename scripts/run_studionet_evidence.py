import json
import time

from genlayer_py import create_account, create_client
from genlayer_py.chains import studionet


ADDRESS = "0x47B351340Fa0B035536a300B9669CAd6A4B1a5a2"
RPC = "https://studio.genlayer.com/api"
CID_A = "Qm" + ("a" * 44)
CID_B = "Qm" + ("b" * 44)


def artifacts():
    return json.dumps([
        {"artifact_key": "ABI_OLD", "artifact_type": "OLD_INTERFACE", "kind": "IPFS", "immutable_id": CID_A, "primary_url": "https://ipfs.io/ipfs/" + CID_A, "fallback_url": "https://dweb.link/ipfs/" + CID_A},
        {"artifact_key": "ABI_NEW", "artifact_type": "NEW_INTERFACE", "kind": "IPFS", "immutable_id": CID_B, "primary_url": "https://ipfs.io/ipfs/" + CID_B, "fallback_url": "https://dweb.link/ipfs/" + CID_B},
    ], sort_keys=True)


def main():
    creator = create_account()
    reviewer = create_account()
    client = create_client(chain=studionet, account=creator, endpoint=RPC)
    review_id = str(client.read_contract(address=ADDRESS, function_name="get_count", account=creator))
    create_tx = client.write_contract(address=ADDRESS, function_name="create_upgrade", account=creator, args=[reviewer.address, "Vault interface upgrade v2", "Assess ABI compatibility, authorization changes, state migration, and declared integration impact.", json.dumps(["VAULT_ADAPTER", "KEEPER"]), artifacts()])
    print(json.dumps({"create_tx": str(create_tx), "review_id": review_id, "creator": creator.address, "reviewer": reviewer.address}, sort_keys=True), flush=True)
    time.sleep(30)
    evaluate_tx = client.write_contract(address=ADDRESS, function_name="evaluate", account=reviewer, args=[review_id])
    print(json.dumps({"review_id": review_id, "evaluate_tx": str(evaluate_tx)}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
