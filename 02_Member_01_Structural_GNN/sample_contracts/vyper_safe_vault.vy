# @version ^0.3.7

balances: public(HashMap[address, uint256])

@external
@payable
def deposit():
    assert msg.value > 0, "Zero deposit"
    self.balances[msg.sender] += msg.value

@external
@nonreentrant("lock")
def withdraw(amount: uint256):
    assert self.balances[msg.sender] >= amount, "Insufficient balance"
    # SAFE: State mutated before external call under nonreentrant guard
    self.balances[msg.sender] -= amount
    send(msg.sender, amount)
