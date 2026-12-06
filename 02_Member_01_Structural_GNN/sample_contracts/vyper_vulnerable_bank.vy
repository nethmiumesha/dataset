# @version ^0.3.7

balances: public(HashMap[address, uint256])

@external
@payable
def deposit():
    self.balances[msg.sender] += msg.value

@external
def withdraw():
    amount: uint256 = self.balances[msg.sender]
    assert amount > 0
    # VULNERABLE: raw_call before state reset
    raw_call(msg.sender, b"", value=amount)
    self.balances[msg.sender] = 0
