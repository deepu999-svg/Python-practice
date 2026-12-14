def print_receipt(transaction_type, amount, new_balance):
    for _ in range(30):
        print("-", end="")
    print()
    print(f"Transaction: {transaction_type}")
    print(f"Amount:      ${amount:.2f}")
    print(f"New Balance: ${new_balance:.2f}")
    for _ in range(30):
        print("-", end="")
    print()


def validate_amount(prompt):
    while True:
        user_input = input(prompt).strip()
        if user_input.isdigit():
            amount = float(user_input)
            if amount > 0:
                return amount
        print("Invalid amount. Enter a whole number greater than 0.")


def authenticate(correct_pin, locked):
    if locked:
        return False, True

    attempts = 0
    while attempts < 3:
        entered_pin = input("Enter your 4-digit PIN: ").strip()
        if entered_pin == correct_pin:
            print("Login successful!")
            return True, False
        
        attempts += 1
        remaining = 3 - attempts
        if remaining > 0:
            print(f"Incorrect PIN. {remaining} attempt(s) remaining.")

    print("Too many failed attempts. Account is now locked.")
    return False, True


def handle_deposit(balance):
    amount = validate_amount("Enter deposit amount (multiples of 10): ")
    if amount % 10 != 0:
        print("Deposit rejected: Amount must be a multiple of 10.")
        return balance

    balance += amount
    print_receipt("Deposit", amount, balance)
    return balance


def handle_withdraw(balance, daily_remaining):
    amount = validate_amount("Enter withdrawal amount (multiples of 10): ")

    if amount % 10 != 0:
        print("Withdrawal rejected: Amount must be a multiple of 10.")
        return balance, daily_remaining
    if amount > balance:
        print("Withdrawal rejected: Insufficient funds.")
        return balance, daily_remaining
    if amount > daily_remaining:
        print("Withdrawal rejected: Exceeds remaining daily withdrawal limit.")
        return balance, daily_remaining

    balance -= amount
    daily_remaining -= amount

    # Calculate bill breakdown using whole numbers
    bill_amount = int(amount)
    hundreds = bill_amount // 100
    bill_amount = bill_amount % 100

    fifties = bill_amount // 50
    bill_amount = bill_amount % 50

    twenties = bill_amount // 20
    bill_amount = bill_amount % 20

    tens = bill_amount // 10

    print(f"Dispensing bills: {hundreds}x100, {fifties}x50, {twenties}x20, {tens}x10")
    print_receipt("Withdrawal", amount, balance)
    return balance, daily_remaining


def handle_transfer(balance, other_balance):
    amount = validate_amount("Enter transfer amount: ")

    if amount > balance:
        print("Transfer rejected: Insufficient funds.")
        return balance, other_balance

    balance -= amount
    other_balance += amount
    print_receipt("Transfer Out", amount, balance)
    return balance, other_balance


def handle_change_pin(current_pin):
    old_pin = input("Enter current PIN: ").strip()
    if old_pin != current_pin:
        print("Incorrect current PIN. PIN unchanged.")
        return current_pin

    new_pin = input("Enter new 4-digit PIN: ").strip()
    if not (len(new_pin) == 4 and new_pin.isdigit()):
        print("Invalid format: PIN must be exactly 4 digits. PIN unchanged.")
        return current_pin

    confirm_pin = input("Confirm new 4-digit PIN: ").strip()
    if new_pin != confirm_pin:
        print("PINs do not match. PIN unchanged.")
        return current_pin

    print("PIN successfully updated.")
    return new_pin


def banking_session(pin, balance, daily_remaining, other_balance):
    while True:
        print("\n--- Banking Menu ---")
        print("1. Check balance")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Transfer")
        print("5. Change PIN")
        print("6. Logout")

        choice = input("Select an option (1-6): ").strip()

        if choice == "1":
            print(f"Current Balance: ${balance:.2f}")
            print(f"Remaining Daily Withdrawal Limit: ${daily_remaining:.2f}")

        elif choice == "2":
            balance = handle_deposit(balance)

        elif choice == "3":
            balance, daily_remaining = handle_withdraw(balance, daily_remaining)

        elif choice == "4":
            balance, other_balance = handle_transfer(balance, other_balance)

        elif choice == "5":
            pin = handle_change_pin(pin)

        elif choice == "6":
            print("Logging out...")
            break

        else:
            print("Invalid menu option. Please choose 1-6.")

    return pin, balance, daily_remaining, other_balance


def main():
    # Account 1 state variables
    u1_pin = "0123"
    u1_balance = 1500.00
    u1_locked = False
    u1_daily_remaining = 1000.00

    # Account 2 state variables
    u2_pin = "9876"
    u2_balance = 500.00
    u2_locked = False
    u2_daily_remaining = 1000.00

    while True:
        print("\n=== ATM MAIN SCREEN ===")
        print("1 = Account 1")
        print("2 = Account 2")
        print("9999 = Shutdown")

        selection = input("Select an option: ").strip()

        if selection == "9999":
            print("Admin shutdown initiated. Powering off...")
            break

        elif selection == "1":
            if u1_locked:
                print("Account locked")
                continue

            logged_in, u1_locked = authenticate(u1_pin, u1_locked)
            if logged_in:
                u1_pin, u1_balance, u1_daily_remaining, u2_balance = banking_session(
                    u1_pin, u1_balance, u1_daily_remaining, u2_balance
                )

        elif selection == "2":
            if u2_locked:
                print("Account locked")
                continue

            logged_in, u2_locked = authenticate(u2_pin, u2_locked)
            if logged_in:
                u2_pin, u2_balance, u2_daily_remaining, u1_balance = banking_session(
                    u2_pin, u2_balance, u2_daily_remaining, u1_balance
                )

        else:
            print("Invalid selection. Please enter 1, 2, or 9999.")


if __name__ == "__main__":
    main()
