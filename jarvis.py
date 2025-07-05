import threading
from internet_check import is_Online
from Alert import Alert
from Data.DLG_Data import online_dlg, offline_dlg
import random
from co_brain import Jarvis
from TextToSpeech.Fast_DF_TTS import speak
from Automation.Battery import check_plug
from Time_Operations.throw_alert import check_schedule, check_Alam
from os import getcwd
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='jarvis.log'
)
logger = logging.getLogger(__name__)

# File paths
Alam_path = f"{getcwd()}\\Alam_data.txt"
file_path = f'{getcwd()}\\schedule.txt'

# Dialog choices
ran_online_dlg = random.choice(online_dlg)
ran_offline_dlg = random.choice(offline_dlg)

def run_thread(target, args=(), name="Thread"):
    try:
        target(*args)
    except Exception as e:
        logger.error(f"Error in {name}: {str(e)}")

def main():
    try:
        if is_Online():
            logger.info("System is online. Starting JARVIS...")
            
            # Initialize all threads
            threads = [
                threading.Thread(target=run_thread, args=(speak, (ran_online_dlg,), "Speech")),
                threading.Thread(target=run_thread, args=(check_plug,), name="Battery"),
                threading.Thread(target=run_thread, args=(check_schedule, (file_path,)), name="Schedule"),
                threading.Thread(target=run_thread, args=(Jarvis,), name="Main"),
                threading.Thread(target=run_thread, args=(check_Alam, (Alam_path,)), name="Alarm")
            ]
            
            # Start speech thread first and wait for it
            threads[0].start()
            threads[0].join()
            
            # Start other threads
            for thread in threads[1:]:
                thread.start()
            
            # Wait for all threads to complete
            for thread in threads[1:]:
                thread.join()
                
            logger.info("All threads completed successfully")
        else:
            logger.warning("System is offline")
            Alert(ran_offline_dlg)
    except Exception as e:
        logger.error(f"Critical error in main: {str(e)}")
        Alert("System encountered an error. Please check logs.")

if __name__ == "__main__":
    main()