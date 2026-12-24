from app.security import hash_password, verify_password

password = "Welcome@123"

hashed = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed)

print("Correct password:",
      verify_password("Welcome@123", hashed))

print("Wrong password:",
      verify_password("WrongPassword", hashed))