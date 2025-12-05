import speech_recognition as sr
import os
import webbrowser
import google.generativeai as genai
from config import apikey
import datetime
import random
import numpy as np


chatStr = ""
# Configure Gemini once
genai.configure(api_key=apikey)

# Configure safety settings to be less restrictive
safety_settings = [
    {
        "category": genai.types.HarmCategory.HARM_CATEGORY_HARASSMENT,
        "threshold": genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH
    },
    {
        "category": genai.types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
        "threshold": genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH
    },
    {
        "category": genai.types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
        "threshold": genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH
    },
    {
        "category": genai.types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
        "threshold": genai.types.HarmBlockThreshold.BLOCK_ONLY_HIGH
    },
]

model = genai.GenerativeModel('gemini-flash-latest', safety_settings=safety_settings)

# https://youtu.be/Z3ZAJoi4x6Q
def chat(query):
    global chatStr
    try:
        print(chatStr)
        chatStr += f"User: {query}\n Pal AI: "
        response = model.generate_content(
            chatStr,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=256,
                top_p=1,
            ),
            safety_settings=safety_settings
        )
        
        # Check if response has content
        if response.candidates and len(response.candidates) > 0:
            candidate = response.candidates[0]
            # Check finish reason - 1=STOP (success), 2=SAFETY (blocked), 3=MAX_TOKENS
            finish_reason = candidate.finish_reason
            
            if finish_reason == 1:  # STOP - normal completion
                try:
                    # Try to get text from response
                    response_text = response.text
                    print(f"Pal AI: {response_text}")
                    say(response_text)
                    chatStr += f"{response_text}\n"
                    return response_text
                except AttributeError:
                    # Fallback: try to get from candidate content
                    if hasattr(candidate, 'content') and candidate.content.parts:
                        response_text = candidate.content.parts[0].text
                        print(f"Pal AI: {response_text}")
                        say(response_text)
                        chatStr += f"{response_text}\n"
                        return response_text
                    else:
                        error_msg = "Sorry, I couldn't extract the response text."
                        print(error_msg)
                        say(error_msg)
                        return error_msg
            elif finish_reason == 2:  # SAFETY - blocked
                error_msg = "I'm sorry, but I can't respond to that request due to safety guidelines. Please try rephrasing your question."
                print(f"Pal AI: {error_msg}")
                say(error_msg)
                # Don't add blocked response to chat history
                chatStr = chatStr.replace(f"User: {query}\n Pal AI: ", "")
                return error_msg
            elif finish_reason == 3:  # MAX_TOKENS
                error_msg = "Response was too long. Please try a shorter question."
                print(f"Pal AI: {error_msg}")
                say(error_msg)
                return error_msg
            else:
                error_msg = f"Response blocked (reason: {finish_reason}). Please rephrase your question."
                print(f"Pal AI: {error_msg}")
                say("Sorry, I couldn't process that. Please try again.")
                chatStr = chatStr.replace(f"User: {query}\n Pal AI: ", "")
                return error_msg
        else:
            error_msg = "Sorry, I couldn't generate a response. Please try again."
            print(error_msg)
            say(error_msg)
            return error_msg
    except AttributeError as e:
        # Fallback to simple response.text access
        try:
            if response and response.text:
                response_text = response.text
                print(f"Pal AI: {response_text}")
                say(response_text)
                chatStr += f"{response_text}\n"
                return response_text
        except:
            pass
        error_msg = "Sorry, I couldn't generate a response. Please try again."
        print(error_msg)
        say(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Sorry, an error occurred: {str(e)}"
        print(error_msg)
        say("Sorry, an error occurred. Please try again.")
        return error_msg


def ai(prompt):
    try:
        text = f"Gemini response for Prompt: {prompt} \n *************************\n\n"
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=256,
                top_p=1,
            )
        )
        
        # Check response properly
        if response.candidates and len(response.candidates) > 0:
            candidate = response.candidates[0]
            if candidate.finish_reason == 1:  # STOP
                if hasattr(candidate, 'content') and candidate.content.parts:
                    response_text = candidate.content.parts[0].text
                    text += response_text
                elif response.text:
                    text += response.text
                else:
                    print("Error: Could not extract response text")
                    return
            else:
                print(f"Error: Response blocked (reason: {candidate.finish_reason})")
                return
        
        if not os.path.exists("Gemini"):
            os.mkdir("Gemini")
        with open(f"Gemini/{''.join(prompt.split('intelligence')[1:]).strip() }.txt", "w") as f:
            f.write(text)
        print(f"Response saved to Gemini folder")
    except Exception as e:
        print(f"Error in AI function: {str(e)}")

def say(text):
    import platform
    if platform.system() == "Windows":
        import pyttsx3
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    else:
        os.system(f'say "{text}"')

def takeCommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        # r.pause_threshold =  0.6
        audio = r.listen(source)
        try:
            print("Recognizing...")
            query = r.recognize_google(audio, language="en-in")
            print(f"User said: {query}")
            return query
        except Exception as e:
            return "Some Error Occurred. Sorry from Pal AI"

if __name__ == '__main__':
    print('Welcome to Pal AI')
    say("Pal AI")
    while True:
        print("Listening...")
        query = takeCommand()
        # todo: Add more sites
        sites = [["youtube", "https://www.youtube.com"], ["wikipedia", "https://www.wikipedia.com"], ["google", "https://www.google.com"],]
        for site in sites:
            if f"Open {site[0]}".lower() in query.lower():
                say(f"Opening {site[0]} sir...")
                webbrowser.open(site[1])
        # todo: Add a feature to play a specific song
        if "open music" in query:
            musicPath = "/Users/harry/Downloads/downfall-21371.mp3"
            os.system(f"open {musicPath}")

        elif "the time" in query:
            musicPath = "/Users/harry/Downloads/downfall-21371.mp3"
            hour = datetime.datetime.now().strftime("%H")
            min = datetime.datetime.now().strftime("%M")
            say(f"Sir time is {hour} bajke {min} minutes")

        elif "open facetime".lower() in query.lower():
            os.system(f"open /System/Applications/FaceTime.app")

        elif "open pass".lower() in query.lower():
            os.system(f"open /Applications/Passky.app")

        elif "Using artificial intelligence".lower() in query.lower():
            ai(prompt=query)

        elif "Pal AI Quit".lower() in query.lower() or "quit".lower() in query.lower():
            exit()

        elif "reset chat".lower() in query.lower():
            chatStr = ""

        else:
            print("Chatting...")
            chat(query)





        # say(query)