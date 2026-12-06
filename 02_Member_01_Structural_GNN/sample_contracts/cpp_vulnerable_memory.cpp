#include <eosio/eosio.hpp>

using namespace eosio;

class [[eosio::contract]] vulnerable_token : public contract {
public:
    using contract::contract;

    [[eosio::action]]
    void transfer(name from, name to, uint64_t amount) {
        // VULNERABLE: Missing require_auth(from) validation
        auto* ptr = (uint64_t*)malloc(sizeof(uint64_t));
        *ptr = amount;
        print("Transferred ", *ptr);
        free(ptr);
    }
};
