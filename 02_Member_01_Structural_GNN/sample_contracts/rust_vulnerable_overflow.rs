use solana_program::{account_info::AccountInfo, entrypoint::ProgramResult, pubkey::Pubkey};

// VULNERABLE: Missing signer verification & unchecked arithmetic
pub fn process_instruction(
    _program_id: &Pubkey,
    accounts: &[AccountInfo],
    instruction_data: &[u8],
) -> ProgramResult {
    let source = &accounts[0];
    let dest = &accounts[1];
    let amount = instruction_data[0] as u64;

    // Direct lamport mutation without signer check
    **source.try_borrow_mut_lamports()? -= amount;
    **dest.try_borrow_mut_lamports()? += amount;
    Ok(())
}
