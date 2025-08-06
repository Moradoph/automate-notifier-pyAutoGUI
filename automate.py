import pyautogui as pa
import pyperclip as pc
import pygetwindow
import requests
import time
import logging
from datetime import datetime

logging.basicConfig(
  level = logging.INFO,
  format = '%(asctime)s - %(levelname)s - %(message)s',
  handlers = [
    logging.StreamHandler()
  ]
)

logger = logging.getLogger(__name__)

BACKEND_API = 'http://localhost:6003/api'
ADDFRIEND_PATH = './assets/addFriends.png'
SEARCHBAR_PATH = './assets/searchGroup.png'
SENDINGFIELD_PATH = './assets/sendingField.png'

target_title = "LINE"

def log_to_backend(action, message=None):
  try:
    log_data = {
      'action': action,
      'message': message,
      'source': 'pyAutoGUI' 
    }
    requests.post(f'{BACKEND_API}/error-logs/', json=log_data, timeout=5)
  except Exception as e:
    logger.error(f'Failed to send log to backen: {str(e)}')
    
def find_line_window():
  try:
    windows = [w for w in pygetwindow.getWindowsWithTitle(target_title) if w.title == target_title]
    if windows:
      win = windows[0]
      win.activate()
      # win.maximize()
      win.restore()
      time.sleep(1)
      return win
    else:
      logger.warning('LINE window found and activated')
      return None
  except Exception as e:
    logger.error(f'Error finding LINE window: {str(e)}')
    return None

def click_chat():
  try:
    location = pa.locateOnScreen(ADDFRIEND_PATH, confidence=0.9)
    if location:
      center_x, center_y = pa.center(location)
      target_x = center_x
      target_y = center_y + 53
      pa.moveTo(target_x, target_y, duration=0.01)
      pa.click()
      # logger.info('Chat button clicked successfully')
      return True
    else:
      logger.warning('Chat button not found')
      return False
  except Exception as e:
    logger.error(f'Error clicking chat button: {str(e)}')
    return False

def search_group(group_name):
  try:
    location = pa.locateOnScreen(SEARCHBAR_PATH, confidence=0.9)
    if location:
      center_x, center_y = pa.center(location)
      pa.moveTo(center_x, center_y)
      pa.click()
      
      time.sleep(0.1)
      
      pc.copy(group_name)
      pa.hotkey('ctrl', 'v')
      
      time.sleep(0.6)
      
      select_y = center_y + 81
      
      pa.moveTo(center_x, select_y, duration=0.01)
      pa.click()
      logger.info(f'Group {group_name} searched succesfully')
      return True
    else:
      logger.warning('Search bar not found')
      return False
  except Exception as e:
    logger.error(f'Error searching group {group_name}: {str(e)}')
    return False

def send_message(message_body):
  try:
    location = pa.locateOnScreen(SENDINGFIELD_PATH, confidence=0.9)
    if location:
      center_x, center_y = pa.center(location)
      
      target_x = center_x
      target_y = center_y - 77
      pa.moveTo(target_x, target_y, duration=0.01)
      pa.click()
      
      pc.copy(message_body)
      pa.hotkey('ctrl', 'v')
      pa.press('enter')
      
      # logger.info('Message sent succesfully')
      return True
    else:
      logger.warning('Sending field not found')
      return False
    
  except Exception as e:
    logger.error(f'Error sending message: {str(e)}')
    return False

def process_messages(messages):
  try:   
    logger.info(f'Retrieved {len(messages)} messages to process')
    
    win = find_line_window()
    if not win:
      log_to_backend('find_window', message='LINE window not found')
      return False

    for message in messages:
      for group in message['group']:
        try: 
          if not click_chat():
            log_to_backend('click_chat', message='Error Clicking Chat button')
            return False

          time.sleep(0.6)

          if not search_group('[BEERTHIP001]'): #! change later
            log_to_backend('search_group', message=f'Error searching group: {group}')
            return False
          
          if not send_message(message['body']):
            log_to_backend('send_message', message=f'Error sending message: {message['_id']}')
            return False
          
          logger.info(f'Message {message['_id']} has been sent to {group} successfully')
          
          #? update message state after sent
          # try:
          #   response = requests.post(f'{BACKEND_API}/message/{message['_id']}/sent')
          # except requests.exceptions.RequestException as e:
          #   error_msg = f'Error sending request to backend POST api/message/:id/sent'
          #   logger.error(error_msg)
          #   log_to_backend("update message's state", error_msg)
            
        except Exception as e:
          error_msg = f'Error proceessing message {group}: {str(e)}'
          logger.error(error_msg)
          log_to_backend('process_message', error_msg)
          continue
        
    win.minimize()
    return True
  
  except Exception as e:
    error_msg = f'Unexpected error in process_messages: {str(e)}'
    logger.error(error_msg)
    log_to_backend
    return False

def get_messages():
  try:
    response = requests.get(f'{BACKEND_API}/message/send', timeout=10)
    response.raise_for_status()
    messages = response.json()
    return messages
  
  except requests.exceptions.RequestException as e:
    error_msg = f'API request failed: {str(e)}'
    logger.error(error_msg)
    log_to_backend('api_request', error_msg)
    return None
  
def main():
  print(f'AUTOMATE SCRIPT on {datetime.now()}')
  
  error_count = 0
  max_consecutive_errors = 1
  
  logger.info('Starting Script...')
  while(True):
    try: 
      messages = get_messages()
      if isinstance(messages, list):
        if messages == []:
          pass
          # logger.info('No messages to send')
          
        elif process_messages(messages):
          error_count = 0
        else:
          logger.critical('Stopping script...')
          break
      else:
        logger.critical('Stopping script...')
        break
      
      time.sleep(15)
    except Exception as e:
      error_count += 1
      error_msg = f'Unexpected error in main loop: {str(e)}'
      logger.error(error_msg)

      log_to_backend('main_loop_error', message=error_msg)
      
      if error_count >= max_consecutive_errors:
        logger.critical(f'Too many consecutive errors ({error_count}). Stopping script')
        break
            
if __name__ == '__main__':
  main()
  