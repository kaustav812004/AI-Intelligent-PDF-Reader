from provision import provision_user

user_context = provision_user(
    username="testuser1",
    user_password="TestUser@123"
)

print("User provisioned:")
print(user_context)
