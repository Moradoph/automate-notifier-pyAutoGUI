import pyautogui as pa
import pyperclip as pc
import pygetwindow
import requests
import time
import logging
import os
import sys
import json
from datetime import datetime
import platform

def load_config():
  config_path = os.getenv('CONFIG_PATH', './config.json')
  try:
    with open(config_path, 'r', encoding='utf-8') as f:
      return json.load(f)
    
  except FileNotFoundError:
    logger.error(f'Config file not found at {config_path}')
    sys.exit(1)
  
  except json.JSONDecodeError as e:
    logger.error(f'Invalid JSON in config file: {e}')
    sys.exit(1)

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and PyInstaller """
    try:
        # PyInstaller สร้าง temp folder ที่ _MEIPASS
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

addfriend_img = resource_path("assets/addFriends.png")
searchbar_img = resource_path("assets/searchGroup.png")
sendingfield_img = resource_path("assets/sendingField.png")

pa.FAILSAFE = False
pa.PAUSE = 0.1
config = load_config()
logging.basicConfig(
  level = logging.INFO,
  format = '%(asctime)s - %(levelname)s - %(message)s',
  handlers = [
    logging.StreamHandler()
  ]
)

logger = logging.getLogger(__name__)

def log_to_backend(action, message=None):
  try:
    if not config['debugged_mode']:
      log_data = {
        'action': action,
        'message': message,
        'source': 'pyAutoGUI' 
      }
      requests.post(f'{config['backend_api']}/error-logs/', json=log_data, timeout=5)
      
  except Exception as e:
    logger.error(f'Failed to send log to backend: {str(e)}')
    
def find_line_window():
  try:
    if config.get('os', 'windows').lower() == 'windows':
      windows = [w for w in pygetwindow.getWindowsWithTitle(config['target_window']) if w.title == config['target_window']]
      if windows:
        win = windows[0]
        win.activate()
        win.restore()
        time.sleep(1)
        return win
      else:
        logger.warning('LINE window not found')
        return None
    elif config.get('os', 'windows').lower() == 'linux':
      import subprocess
      try:
        subprocess.run(['wmctrl', '-a', config['target_window']], check=True)
        time.sleep(1)
        return True
      except Exception as e:
        logger.warning('LINE window not found')
        return None
  except Exception as e:
    logger.error(f'Error finding LINE window: {str(e)}')
    return None

def click_chat():
  try:
    location = pa.locateOnScreen(addfriend_img, confidence=config['confidence'])
    if location:
      center_x, center_y = pa.center(location)
      target_x = center_x
      target_y = center_y + config['offsets']['addfriend_y']
      pa.moveTo(target_x, target_y, duration=config['delays']['move_duration'])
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
    location = pa.locateOnScreen(searchbar_img, confidence=config['confidence'])
    if location:
      center_x, center_y = pa.center(location)
      pa.moveTo(center_x, center_y)
      pa.click()
      
      time.sleep(0.1)
      
      pc.copy(group_name)
      pa.hotkey('ctrl', 'v')
      
      time.sleep(0.6)
      
      select_y = center_y + config['offsets']['search_select_y']
      
      pa.moveTo(center_x, select_y, duration=config['delays']['move_duration'])
      pa.click()
      # logger.info(f'Group {group_name} searched succesfully')
      return True
    else:
      logger.warning('Search bar not found')
      return False
  except Exception as e:
    logger.error(f'Error searching group {group_name}: {str(e)}')
    return False

def send_message(message_body):
  try:
    location = pa.locateOnScreen(sendingfield_img, confidence=config['confidence'])
    if location:
      center_x, center_y = pa.center(location)
      
      target_x = center_x
      target_y = center_y + config['offsets']['sendingfield_y']
      pa.moveTo(target_x, target_y, duration=config['delays']['move_duration'])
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
          if config['debugged_mode']:
            group = config['debugged_group']
            
          if not click_chat():
            log_to_backend('click_chat', message='Error Clicking Chat button')
            return False

          time.sleep(0.5)

          if not search_group(group):
            log_to_backend('search_group', message=f'Error searching group: {group}')
            return False
          
          time.sleep(0.5)
          
          if not send_message(message['body']):
            log_to_backend('send_message', message=f'Error sending message: {message['_id']}')
            return False
          
          
          #? update message state after sent
          if not config['debugged_mode']:
            try:
              response = requests.put(f'{config['backend_api']}/message/{message['_id']}/sent')
            except requests.exceptions.RequestException as e:
              error_msg = f'Error sending request to backend POST api/message/:id/sent'
              logger.error(error_msg)
              log_to_backend("update message's state", error_msg)
          
          logger.info(f'Message [{message['_id']}] has been sent')
            
        except Exception as e:
          error_msg = f'Error proceessing message {group}: {str(e)}'
          logger.error(error_msg)
          log_to_backend('process_message', error_msg)
          continue 
        
    if not click_chat():
      log_to_backend('click_chat', message='Error Clicking Chat button')
      return False

    time.sleep(0.5)

    if not search_group(config['debugged_group']):
      log_to_backend('search_group', message=f'Error searching group: {group}')
      return False
    
    return True
  
  except Exception as e:
    error_msg = f'Unexpected error in process_messages: {str(e)}'
    logger.error(error_msg)
    log_to_backend
    return False

def get_messages():
  try:
    response = requests.get(f'{config['backend_api']}/message/send', timeout=10)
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
  max_consecutive_errors = config['max_consecutive_errors']
  
  logger.info('Starting Script...')
  if config['debugged_mode']:
    logger.info('Running on Debugging Mode')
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
