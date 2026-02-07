from web3 import Web3
from solcx import compile_source, install_solc,set_solc_version
import json
install_solc('0.8.19')
set_solc_version('0.8.19')
with open('ImageRegistry.sol','r') as file:
	contract_source=file.read()
compiled_sol=compile_source(contract_source)
contract_interface=compiled_sol['<stdin>:ImageRegistry']
bytecode=contract_interface['bin']
abi=contract_interface['abi']
ALCHEMY_URL="https://eth-sepolia.g.alchemy.com/v2/3-UGoEtYQEqmQR3SgyAK4"
PRIVATE_KEY="b46d4a9cfe3b44f35583687d89712b9c6ca9673088154d27150e343aa99c582b"
web3=Web3(Web3.HTTPProvider(ALCHEMY_URL))
account=web3.eth.account.from_key(PRIVATE_KEY)
print(f"Connected: {web3.is_connected()}")
print(f"Deploying from account: {account.address}")
print(f"Account balance: {web3.eth.get_balance(account.address)/10**18} ETH")
ImageRegistry = web3.eth.contract(abi=abi, bytecode=bytecode)

transaction=ImageRegistry.constructor().build_transaction({
	'from': account.address,
	'nonce': web3.eth.get_transaction_count(account.address),
	'gas': 2000000,
	'gasPrice': web3.eth.gas_price*2
})

signed_txn = account.sign_transaction(transaction)
tx_hash = web3.eth.send_raw_transaction(signed_txn.raw_transaction)

print(f"\nDeploying contract...")
print(f"Transaction hash: {web3.to_hex(tx_hash)}")

tx_reciept = web3.eth.wait_for_transaction_receipt(tx_hash)
contract_address=tx_reciept.contractAddress

print(f"\n CONTRACT DEPLOYES!")
print(f"Contract Address: {contract_address}")

with open('contract_abi.json', 'w') as f:
	json.dump(abi, f)
with open('contract_address.txt', 'w') as f:
	f.write(contract_address)
print("\n ABI saved to contract_abi.json")
print("Address saved to contract_address.txt")



