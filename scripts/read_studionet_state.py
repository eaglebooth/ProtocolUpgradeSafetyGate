import sys

from genlayer_py import create_account, create_client
from genlayer_py.chains import studionet


client = create_client(chain=studionet, account=create_account(), endpoint="https://studio.genlayer.com/api")
print(client.read_contract(address="0x47B351340Fa0B035536a300B9669CAd6A4B1a5a2", function_name="get_upgrade", args=[sys.argv[1]]))
