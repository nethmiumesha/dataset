#include <eosio/eosio.hpp>
#include <eosio/asset.hpp>

using namespace eosio;

class [[eosio::contract]] safe_dex : public contract {
public:
    using contract::contract;

    [[eosio::action]]
    void withdraw(name user, asset quantity) {
        // SAFE: Strict authority validation & check assertion
        require_auth(user);
        check(quantity.is_valid(), "invalid quantity");
        check(quantity.amount > 0, "must withdraw positive quantity");
    }
};
