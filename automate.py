import pyautogui as pa
import pyperclip as pc
import requests
import time
import logging
import os
import sys
import json
from datetime import datetime
import platform
import subprocess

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
      import pygetwindow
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
      try:
        result = subprocess.run(['which', 'wmctrl'], capture_output=True, text=True)
        if result.returncode != 0:
          logger.error('wmctrl not found. Please install it: sudo apt-get install wmctrl')
          return None
          
        result = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True)
        if result.returncode == 0:
          windows = result.stdout.strip().split('\n')
          line_window = None
          for window in windows:
            if config['target_window'] in window:
              line_window = window
              break
          
          if line_window:
            window_id = line_window.split()[0]
            subprocess.run(['wmctrl', '-i', '-a', window_id], check=True)
            time.sleep(1)
            return True
          else:
            logger.warning('LINE window not found')
            return None
        else:
          logger.error('Failed to list windows with wmctrl')
          return None
      except Exception as e:
        logger.error(f'Error using wmctrl: {str(e)}')
        try:
          result = subprocess.run(['which', 'xdotool'], capture_output=True, text=True)
          if result.returncode != 0:
            logger.error('xdotool not found. Please install it: sudo apt-get install xdotool')
            return None
            
          subprocess.run(['xdotool', 'search', '--name', config['target_window'], 'windowactivate'], check=True)
          time.sleep(1)
          return True
        except Exception as e2:
          logger.error(f'Error using xdotool: {str(e2)}')
          return None
  except Exception as e:
    logger.error(f'Error finding LINE window: {str(e)}')
    return None

def click_chat():
  try:
    location = pa.locateOnScreen(config['assets']['addfriend_path'], confidence=config['confidence'])
    if location:
      center_x, center_y = pa.center(location)
      pa.moveTo(center_x, center_y, duration=config['delays']['move_duration'])
      pa.click()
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
    location = pa.locateOnScreen(config['assets']['searchIcon_path'], confidence=config['confidence'])
    if location:
      center_x, center_y = pa.center(location)

      select_x = center_x + config['offsets']['search_select_x']
      # select_y = center_y + config['offsets']['search_select_y']
      select_y = center_y

      pa.moveTo(select_x, select_y, duration=config['delays']['move_duration'])
      pa.click()
      
      time.sleep(0.1)
      
      pc.copy(group_name)
      pa.hotkey('ctrl', 'v')
      
      time.sleep(0.6)
      
      select_y = select_y + config['offsets']['search_select_y']
      
      pa.moveTo(select_x, select_y, duration=config['delays']['move_duration'])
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
    location = pa.locateOnScreen(config['assets']['sendingfield2_path'], confidence=config['confidence'])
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
            group = '[TESTING]'
            
          if not click_chat():
            log_to_backend('click_chat', message='Error Clicking Chat button')
            return False

          time.sleep(0.6)

          if not search_group(group):
            log_to_backend('search_group', message=f'Error searching group: {group}')
            return False
          
          if not send_message(message['body']):
            log_to_backend('send_message', message=f'Error sending message: {message['_id']}')
            return False
          
          if not config['debugged_mode']:
            try:
              response = requests.post(f'{config['backend_api']}/message/{message['_id']}/sent')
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
    
    if config.get('os', 'windows').lower() == 'linux':
      try:
        subprocess.run(['wmctrl', '-r', config['target_window'], '-b', 'add,hidden'], check=False)
      except:
        pass
    else:
      win.minimize()
    return True
  
  except Exception as e:
    error_msg = f'Unexpected error in process_messages: {str(e)}'
    logger.error(error_msg)
    log_to_backend('process_message', error_msg)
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
