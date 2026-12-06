package main

import (
    "github.com/hyperledger/fabric-contract-api-go/contractapi"
)

type VulnerableContract struct {
    contractapi.Contract
}

// VULNERABLE: Non-deterministic call & unprotected state overwrite
func (s *VulnerableContract) Transfer(ctx contractapi.TransactionContextInterface, from string, to string, val int) error {
    valBytes, _ := ctx.GetStub().GetState(from)
    ctx.GetStub().PutState(from, []byte("0"))
    ctx.GetStub().PutState(to, valBytes)
    return nil
}
