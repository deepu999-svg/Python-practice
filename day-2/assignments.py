import string

def check_password(password):
    special = ['!', '@', '#', '$', '%', '^', '&', '*']
    digits = list(string.digits)
    capital_letters = list(string.ascii_uppercase)
    small_letters = list(string.ascii_lowercase)

    # 1. Check special character
    if any(char in special for char in password):
        print("[done] special character included")
        special_point = True
    else:
        print("[missing] include a special character [!@#$%^&*]")
        special_point = False

    # 2. Check length
    if len(password) >= 8:
        print("[done] minimum length of 8 met")
        length_point = True
    else:
        print("[missing] minimum length of the password is 8")
        length_point = False

    # 3. Check digits
    if any(char in digits for char in password):
        print("[done] digits are in the password")
        digit_point = True
    else:
        print("[missing] digits are not in the password")
        digit_point = False

    # 4. Check lowercase letters
    if any(char in small_letters for char in password):
        print("[done] included a small letter")
        small_point = True
    else:
        print("[missing] didn't include a small letter")
        small_point = False

    # 5. Check uppercase letters
    if any(char in capital_letters for char in password):
        print("[done] included a capital letter")
        capital_point = True
    else:
        print("[missing] didn't include a capital letter")
        capital_point = False

    # Final validation & confirmation
    if special_point and length_point and digit_point and small_point and capital_point:
        while True:
            re_password = input("\nAll requirements met! Re-enter the password to confirm: ")
            if re_password == password:
                print("Password created successfully!")
                return True
            else:
                print("Passwords do not match. Try again.")
    else:
        print("\nRead the instructions above and enter a strong password.\n")
        return False


flags = False
while not flags:
    password = input("Please enter a strong password: ")
    flags = check_password(password)
