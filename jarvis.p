def open_app(app_name):
    print(f"Jarvis:opening {app_name}")
running = True

print("Jarvis: Hello! Type a command. Type 'exit' to quit.")

while running:
    command = input("You: ")

    if command == "exit":
        running = False
        print("Jarvis: Goodbye!")
    elif command == "open chrome":
        open_app("chrome")
    elif command == "open youtube":
        open_app("youtube")
    else:
        print("Jarvis: Command not recognized")

