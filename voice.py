import pyttsx3
import subprocess

engine = pyttsx3.init(driverName='espeak')

# Female-like settings
engine.setProperty('voice', 'en+f3')
engine.setProperty('rate', 155)

def ask_llama(prompt):
    result = subprocess.run(
        ["ollama", "run", "llama3.2"],
        input=prompt,
        text=True,
        capture_output=True
    )
    return result.stdout

while True:
    user_input = input("You: ")
    if user_input.strip() =='q':
        break
    response = ask_llama(user_input)
    print("Llama:", response)

    engine.say(response)
    engine.runAndWait()
