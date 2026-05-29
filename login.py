class Login:

    def __init__(self):

        self.username = "admin"
        self.password = "@pass^word#$!"


    def authenticate(self):

        attempts = 3

        while attempts > 0:

            username = input("Enter username: ")
            password = input("Enter password: ")

            if username == self.username and password == self.password:

                print("\n✅ Login successful")
                return True

            else:

                attempts -= 1

                print(f"\n❌ Invalid credentials ({attempts} attempts left)")

        print("\n❌ Too many failed attempts")

        return False