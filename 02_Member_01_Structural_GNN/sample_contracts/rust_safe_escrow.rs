use anchor_lang::prelude::*;

declare_id!("SafeEscrow111111111111111111111111111111111");

#[program]
pub mod safe_escrow {
    use super::*;

    pub fn withdraw(ctx: Context<Withdraw>, amount: u64) -> Result<()> {
        let vault = &mut ctx.accounts.vault;
        require!(vault.balance >= amount, EscrowError::InsufficientFunds);
        // SAFE: Checked math and Anchor signer constraints
        vault.balance = vault.balance.checked_sub(amount).ok_or(EscrowError::MathUnderflow)?;
        Ok(())
    }
}

#[derive(Accounts)]
pub struct Withdraw<'info> {
    #[account(mut, has_one = authority)]
    pub vault: Account<'info, Vault>,
    pub authority: Signer<'info>,
}
