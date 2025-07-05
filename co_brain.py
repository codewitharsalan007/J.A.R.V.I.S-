from Automation.Automation_Brain import Auto_main_brain,clear_file
from NetHyTechSTT.listen import listen
from TextToSpeech.Fast_DF_TTS import speak
import threading
import webbrowser
import requests
import wikipedia
from Data.DLG_Data import online_dlg,offline_dlg
import random
import logging
import os
from Automation.Battery import battery_Alert
from Time_Operations.brain import input_manage,input_manage_Alam
from Brain.brain import Main_Brain
from Features.create_file import create_file
from Vision.Vbrain import *
from Vision.MVbrain import *
from Weather_Check.check_weather import get_weather_by_address
from Whatsapp_automation.wa import send_msg_wa
from TextToImage.gen_image import generate_image
from Features.mike_health import mike_health
from Features.speaker_health import speaker_health_test
from Features.br_persentage import check_br_persentage
from Features.set_br import set_brightness_windows
from Features.set_get_volume import *
from Features.check_running_app import *
from External_APIs.gemini import generate_text

# Set up logging with more detail
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jarvis_debug.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

numbers = ["1:","2:","3:","4:","5:","6:","7:","8:","9:"]
spl_numbers = ["11:","12:"]

ran_online_dlg = random.choice(online_dlg)
ran_offline_dlg = random.choice(offline_dlg)

def check_system_health():
    try:
        requests.get("https://www.google.com", timeout=5)
        logger.info("Internet connection: OK")
        input_file = os.path.join(os.getcwd(), "input.txt")
        if not os.path.exists(input_file):
            with open(input_file, "w") as f:
                f.write("")
        logger.info("Input file: OK")
        log_file = os.path.join(os.getcwd(), "log.txt")
        if not os.path.exists(log_file):
            with open(log_file, "w") as f:
                f.write("")
        logger.info("Log file: OK")
        return True
    except Exception as e:
        logger.error(f"System health check failed: {str(e)}")
        return False

def handle_quick_commands(text):
    try:
        if "weather" in text:
            location = text.replace("weather", "").replace("in", "").strip()
            if not location:
                location = "current location"
            return get_weather_by_address(location)
        elif "youtube" in text:
            query = text.replace("youtube", "").strip()
            if query:
                url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            else:
                url = "https://www.youtube.com"
            webbrowser.open(url)
            return f"Opening YouTube {f'and searching for {query}' if query else ''}"
        elif "wikipedia" in text or "about" in text:
            query = text.replace("wikipedia", "").replace("about", "").strip()
            try:
                summary = wikipedia.summary(query, sentences=2)
                return summary
            except wikipedia.exceptions.DisambiguationError as e:
                return f"There are multiple results for {query}. Please be more specific."
            except wikipedia.exceptions.PageError:
                return f"Sorry, I couldn't find any information about {query}"
        return None
    except Exception as e:
        logger.error(f"Error in quick commands: {str(e)}")
        return f"I encountered an error processing the command: {str(e)}"

def process_command(text):
    try:
        quick_response = handle_quick_commands(text)
        if quick_response:
            return quick_response
        if text.startswith('/'):
            text = text[1:].strip()
        if not text.startswith('jarvis'):
            text = f"jarvis {text}"
        response = Main_Brain(text)
        return response
    except Exception as e:
        logger.error(f"Error processing command: {str(e)}")
        return "I encountered an error processing that command. Please try again."

def check_inputs():
    output_text = ""
    input_file = os.path.join(os.getcwd(), "input.txt")
    logger.info("Starting input monitoring...")
    if not check_system_health():
        speak("Warning: System health check failed. Some features may not work properly.")

    while True:
        try:
            if not os.path.exists(input_file):
                with open(input_file, "w") as f:
                    f.write("")
            with open(input_file, "r", encoding='utf-8') as file:
                input_text = file.read().lower().strip()
            if not input_text or input_text == output_text:
                continue
            output_text = input_text
            logger.info(f"Processing input: {input_text}")

            if output_text.startswith('/') or any(keyword in output_text for keyword in ['weather', 'youtube', 'wikipedia', 'about']):
                response = process_command(output_text)
                speak(response)
                clear_file()
                continue

            if output_text.startswith(("tell me", "set alarm")):
                output_text = output_text.replace(" p.m.", "PM").replace(" a.m.", "AM")
                if any(num in output_text for num in ["11:", "12:"]):
                    if output_text.startswith("tell me"):
                        input_manage(output_text)
                    else:
                        input_manage_Alam(output_text)
                else:
                    for number in numbers:
                        if number in output_text:
                            output_text = output_text.replace(number, f"0{number}")
                            if output_text.startswith("tell me"):
                                input_manage(output_text)
                            else:
                                input_manage_Alam(output_text)
                clear_file()

            elif "jarvis" in output_text:
                with open('log.txt', 'a', encoding='utf-8') as f:
                    f.write(f'\nYou: {output_text}')
                    response = Main_Brain(output_text)
                    f.write(f'\njarvis: {response}')
                    speak(response)

            elif output_text.startswith("create") and "file" in output_text:
                create_file(output_text)

            elif any(phrase in output_text for phrase in ["what is this", "what can you see"]):
                image_path = "captured_image.png"
                if capture_image_and_save(image_path):
                    encoded_image = encode_image_to_base64(image_path)
                    answer = vision_brain(encoded_image)
                    speak(answer)

            elif "mobile camera" in output_text:
                image_path = "captured_image.png"
                if capture_image_and_save(image_path):
                    encoded_image = encode_image_to_base64(image_path)
                    answer = mobile_vision_brain(encoded_image)
                    speak(answer)

            elif "send a message on whatsapp" in output_text.lower():
                send_msg_wa()

            elif "generate image" in output_text:
                prompt = output_text.replace("generate image", "").strip()
                generate_image(prompt)
                speak("Image generated successfully")

            elif any(check in output_text for check in ["check mike", "check microphone"]):
                mike_health()
            elif "check speaker" in output_text:
                speaker_health_test()
            elif "check brightness percentage" in output_text:
                check_br_persentage()
            elif "set brightness percentage" in output_text:
                value = output_text.replace("set brightness percentage", "").strip()
                try:
                    set_brightness_windows(int(value))
                except ValueError:
                    speak("Please provide a valid brightness percentage")
            elif "check volume level" in output_text:
                get_volume_windows()
            elif "set volume level" in output_text:
                try:
                    value = output_text.replace("set volume level", "").replace("%", "").strip()
                    set_volume_windows(int(value))
                except ValueError:
                    speak("Please provide a valid volume level")
            elif "check running application" in output_text:
                check_running_app()

            else:
                if output_text.strip().endswith("artificial intelligence"):
                    logger.info("Using Gemini for AI-specific query")
                    response = generate_text(output_text)
                    speak(response)
                else:
                    Auto_main_brain(output_text)

        except Exception as e:
            logger.error(f"Error processing input: {str(e)}")
            error_msg = f"I encountered an error: {str(e)}. To fix this:\n"
            error_msg += "1. Check your internet connection\n"
            error_msg += "2. Make sure the input.txt file exists\n"
            error_msg += "3. Try restarting the system\n"
            error_msg += "4. Check jarvis_debug.log for more details"
            speak(error_msg)

def Jarvis():
    try:
        logger.info("Initializing JARVIS...")
        clear_file()
        if not check_system_health():
            speak("Warning: System health check failed. Some features may not work properly. Please check jarvis_debug.log for details.")
        t1 = threading.Thread(target=listen, name="ListenThread")
        t2 = threading.Thread(target=check_inputs, name="InputThread")
        t1.start()
        t2.start()
        t1.join()
        t2.join()
    except Exception as e:
        logger.error(f"Error in Jarvis main function: {str(e)}")
        speak("I encountered a critical error. Please check jarvis_debug.log for details and try these steps:\n"
              "1. Check your internet connection\n"
              "2. Make sure all required files exist\n"
              "3. Restart the system\n"
              "4. If the problem persists, check the error logs")
