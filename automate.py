import pyautogui as pa
import pyperclip as pc
import pygetwindow
import requests
import time
import logging

logging.basicConfig(
  level = logging.INFO,
  format = '%(asctime)s - %(levelname)s - %(message)s',
  handlers = [
    logging.FileHandler('automate.log', encoding='utf-8'),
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
      logger.info('Chat button clicked successfully')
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
      
      logger.info('Message sent succesfully')
      return True
    else:
      logger.warning('Sending field not found')
      return False
    
  except Exception as e:
    logger.error(f'Error sending message: {str(e)}')
    return False
    
def main():
  while(True):
    response = requests.get(f'{BACKEND_API}/message/send', timeout=10)
    messages = response.json()
    if isinstance(messages, list) and len(messages) == 0:
      time.sleep(15)
    else: 
      win = find_line_window()
      if win:
        for message in messages:
          for group in message['group']:
            if not click_chat():
              log_to_backend('click_chat', message='Error Clicking Chat button')
              continue

            time.sleep(0.6)

            if not search_group('[BEERTHIP001]'): #! change later
              log_to_backend('search_group', message=f'Error searching group: {group}')
              continue
            
            if not send_message(message['body']):
              log_to_backend('send_message', message=f'Error sending message: {message['_id']}')
              continue
             
            logger.info(f'Message {message['_id']} has been sent to {group} successfully')
        win.minimize()
        response.post(f'{BACKEND_API}/message/send')
      else: 
        print('Line not found')
        
if __name__ == '__main__':
  main()
  