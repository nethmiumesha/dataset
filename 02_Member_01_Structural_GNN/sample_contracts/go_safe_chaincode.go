package main

import (
    "fmt"
    "strconv"
    "github.com/hyperledger/fabric-contract-api-go/contractapi"
)

type SafeContract struct {
    contractapi.Contract
}

func (s *SafeContract) Transfer(ctx contractapi.TransactionContextInterface, from string, to string, amount int) error {
    fromBytes, err := ctx.GetStub().GetState(from)
    if err != nil || fromBytes == nil {
        return fmt.Errorf("account does not exist")
    }
    bal, _ := strconv.Atoi(string(fromBytes))
    if bal < amount {
        return fmt.Errorf("insufficient balance")
    }
    newBal := bal - amount
    return ctx.GetStub().PutState(from, []byte(strconv.Itoa(newBal)))
}
