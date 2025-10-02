import cv2
import numpy as np
import pyautogui
import time
import mss
import pygetwindow as gw
import os

# --- CONFIGURATION ---
# IMPORTANT: Change this to the exact title of your game's window.
GAME_WINDOW_TITLE = "DRAGON QUEST III HD-2D Remake" 

# Path to the reference image that indicates a battle is active.
# You MUST create this image yourself. See setup_guide.md for instructions.
BATTLE_INDICATOR_IMAGE = "battle_indicator.png"

# The confidence threshold for matching the battle indicator. 0.7 means 70% similar.
# You might need to adjust this value based on your game's graphics.
CONFIDENCE_THRESHOLD = 0.7

# Time delays (in seconds)
MOVE_INTERVAL = 0.2  # Time to wait between left/right movements
BATTLE_ACTION_DELAY = 1.0 # Time to wait between spacebar presses in battle

def capture_game_window(window):
    """
    Captures a screenshot of the specified game window.
    Handles multiple monitors and negative coordinates by focusing only on the window.
    """
    if not window:
        return None

    # Get window position and size
    # This correctly handles window placement on any monitor.
    x, y, width, height = window.left, window.top, window.width, window.height
    
    # Define the region to capture
    monitor = {"top": y, "left": x, "width": width, "height": height}

    with mss.mss() as sct:
        # Grab data from the specified monitor region
        img = sct.grab(monitor)
        # Convert to an OpenCV BGR image
        img = np.array(img)
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        return img

def is_in_battle(game_window, template_image):
    """
    Checks if the game is currently in a battle by looking for the template image.
    """
    screenshot = capture_game_window(game_window)
    if screenshot is None:
        print("Could not capture game window.")
        return False

    # Convert both images to grayscale for more reliable matching
    gray_screenshot = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
    gray_template = cv2.cvtColor(template_image, cv2.COLOR_BGR2GRAY)

    # Perform template matching
    # TM_CCOEFF_NORMED gives a value between 0 and 1 for confidence
    result = cv2.matchTemplate(gray_screenshot, gray_template, cv2.TM_CCOEFF_NORMED)
    
    # Find the maximum correlation value (the confidence score)
    _min_val, max_val, _min_loc, _max_loc = cv2.minMaxLoc(result)

    print(f"Battle detection confidence: {max_val:.2f}")

    # If the best match is above our threshold, we are in battle
    return max_val >= CONFIDENCE_THRESHOLD

def main():
    """
    Main function to run the XP grinding loop.
    """
    print("--- XP Grinder Initializing ---")

    # Check if the battle indicator image exists
    if not os.path.exists(BATTLE_INDICATOR_IMAGE):
        print(f"\nERROR: The reference image '{BATTLE_INDICATOR_IMAGE}' was not found.")
        print("Please create this file by taking a screenshot of a unique in-battle element.")
        print("Follow the instructions in setup_guide.md.\n")
        return

    # Load the battle indicator image from disk
    template = cv2.imread(BATTLE_INDICATOR_IMAGE)
    if template is None:
        print(f"ERROR: Failed to load '{BATTLE_INDICATOR_IMAGE}'.")
        return
        
    print(f"Successfully loaded '{BATTLE_INDICATOR_IMAGE}'.")

    # Find the game window
    print(f"Searching for game window with title: '{GAME_WINDOW_TITLE}'...")
    game_window = None
    while game_window is None:
        try:
            game_window = gw.getWindowsWithTitle(GAME_WINDOW_TITLE)[0]
        except IndexError:
            print("Game window not found. Make sure the game is running and the title is correct. Retrying in 5 seconds...")
            time.sleep(5)
    
    # Bring the window to the front
    try:
        game_window.activate()
        print("Game window found and activated!")
    except Exception as e:
        print(f"Could not activate game window, but will proceed. Error: {e}")

    # Enable PyAutoGUI's failsafe to stop the script by moving the mouse to a corner
    pyautogui.FAILSAFE = True
    print("\n--- Starting Automation ---")
    print("To stop the script, move your mouse to any corner of the screen.")

    # Variable to alternate movement
    move_direction = 'a'

    try:
        while True:
            # Re-check window in case it was closed
            if not game_window.isActive:
                 print("Game window is no longer active. Pausing script...")
                 game_window.activate()
                 time.sleep(3)


            if is_in_battle(game_window, template):
                print("Battle detected! Pressing spacebar...")
                pyautogui.keyDown('space')
                time.sleep(0.1)  # Hold space for a short moment
                pyautogui.keyUp('space')
                time.sleep(BATTLE_ACTION_DELAY)
            else:
                print(f"Not in battle. Moving character (pressing '{move_direction}')...")
                pyautogui.keyDown(move_direction)
                time.sleep(0.25)  # Hold key for a short moment
                pyautogui.keyUp(move_direction)
                
                # Switch direction for the next movement
                if move_direction == 'a':
                    move_direction = 'd'
                else:
                    move_direction = 'a'
                
                time.sleep(MOVE_INTERVAL)

    except pyautogui.FailSafeException:
        print("\nFailsafe triggered. Script stopped by user.")
    except KeyboardInterrupt:
        print("\nScript stopped by user (Ctrl+C).")
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
    finally:
        print("--- XP Grinder Shutting Down ---")

if __name__ == "__main__":
    main()
