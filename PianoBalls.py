import pygame
import sys
import os
import traceback
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

# Get the parent directory of "20250310-PianoBalls"
parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Add "20250423-MIDICSVProcessing" to sys.path
midi_csv_path = os.path.join(parent_dir, "20250423-MIDICSVProcessing")
sys.path.append(midi_csv_path)

# Import the midi processing modules
import quantize_csv  
import convert_csv_to_mid
    
# t = √(2h/g)
# time will be expressed in frames but  (default frame rate is 60.) 
# 
def get_formatted_datetime():
    now = datetime.now()
    formatted_time = now.strftime("%Y%m%d_%H%M%S") + f"_{now.microsecond // 1000:03d}"
    return formatted_time

def ensure_folder_exists(folder_path):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"Folder '{folder_path}' created.")
    else:
        print(f"Folder '{folder_path}' already exists.")
        
def is_any_ball_outside_screen_dimensions(screen, circles):
    return True
    
def save_and_restart_recording():
    global curr_output_file_path_no_ext
    global out_file
    global frame_number
    global fps
    global saved_folder       
    out_file.write(f"R,{frame_number/fps*1000},0,,,,,,0\n")
    out_file.close()
    print(f"{curr_output_file_path_no_ext}.csv saved")
    quantize_csv.quantize_csv(f"{curr_output_file_path_no_ext}.csv", 
                 ev_type_col_index=1, 
                 offset_event_id="N", 
                 start_time_col_idx=2, 
                 tempo_beats_per_minute=120, 
                 subdivision=12, 
                 tempo_output_column_idx=14,
                 quantization_filter=[1,0,0,1,1,0,1,0,1,1,0,0])
    print(f"{curr_output_file_path_no_ext} quantized")             
    convert_csv_to_mid.convert_csv_to_mid(f"{curr_output_file_path_no_ext}-120bpm12div.csv", ticks_per_beat_midi_resolution=840)
    print(f"{curr_output_file_path_no_ext} converted to midi")             
    curr_output_file_path_no_ext = f"{saved_folder}\\{get_formatted_datetime()}"
    out_file = open(f"{curr_output_file_path_no_ext}.csv", "w")
    out_file.write(f"R,10,127,,,,,,0\n")
    print(f"recording {curr_output_file_path_no_ext}")
    pygame.display.set_caption(f"{app_name} {app_version}. Recording to {curr_output_file_path_no_ext}. Press r to start a new recording. {win_title_tag}")
    
try:
    # Your main script code here
    app_name = "PianoBalls"
    app_version = "20250424_1213"
    # Initialize Pygame
    pygame.init()
    # Global variables
    default_fps = 60
    fps = default_fps
    win_title_tag = "Use 1-9 to add more balls, and arrows to move. Del to delete, etc."
    saved_folder = "saved_performances"
    ensure_folder_exists(saved_folder)
    curr_output_file_path_no_ext = f"{saved_folder}\\{get_formatted_datetime()}"
    default_piano_note_duration_ms = 4000
    # Colors
    BLACK = (0, 0, 0)
    GREEN = (0, 255, 0)
    ORANGE = (255, 165, 0)
    RED = (255, 0, 0)
    WHITE = (255, 255, 255)
    NUM_PIANO_RECTANGLES = 88
    LEFT_BUTTON = 1
    side_motion_push_increment_value = 0.1
    side_multiplier = 10    
    curr_push_increment_value = 0
    vertical_motion_push_increment_value = 0.4
    vertical_multiplier = 2
    # Initial window size
    INITIAL_WIDTH = 1280
    curr_screen_width = INITIAL_WIDTH
    INITIAL_HEIGHT = 720
    curr_screen_height = INITIAL_HEIGHT
    AUDIO_SAMPLES_GENERAL_PATH = "sD:/z/Production/ProductionTools/VirtualInstruments/SampleLibrary/5800_20080807_ch1/" # 60/5800_20080807_ch1-n60-v416.wav"
    SAMPLEFILE_FRONT_TAG = "5800_20080807_ch1-n"
    SAMPLEFILE_END_TAG = "-v416.wav"
    script_dir = os.path.dirname(os.path.abspath(__file__))
    substring_to_replace = "\\"
    replacement_substring = "/"
    script_dir = script_dir.replace(substring_to_replace, replacement_substring)
    print("script_dir=" + script_dir)
    test_audio_path = script_dir + "/resources/5800_20080807_ch1-n60-v416.wav"

    sound = pygame.mixer.Sound(test_audio_path)
    pygame.mixer.set_num_channels(128)
    piano_rectangle_width = curr_screen_width / NUM_PIANO_RECTANGLES
    piano_rectangles_left_x_coordinates = [i * piano_rectangle_width for i in range(NUM_PIANO_RECTANGLES)]
    # active
    #print(piano_rectangles_left_x_coordinates )

    sounds = []    
    out_file = open(f"{curr_output_file_path_no_ext}.csv", "w")
    out_file.write(f"R,10,127,,,,,,0\n")

    

    
    #exit()
    # Function to maintain aspect ratio while resizing
    def on_quit():
        # Show a dialog with Yes/No options.
        answer = messagebox.askyesno("Confirm Quit", "Are you sure you want to quit?")
        if answer:
            # Code executed if "Yes" is clicked.
            print("User confirmed quit. Performing cleanup...")
            # Replace with any additional actions (such as saving user state)
            #root.destroy()  # Closes the GUI window.
            return 1
        else:
            # Optionally handle the "No" response.
            print("User cancelled quitting. Continuing the program.")
            return 0
            
    def maintain_aspect_ratio(screen, width, height):
        aspect_ratio = width / height
        new_width = screen.get_height() * aspect_ratio
        return int(new_width), screen.get_height()

    def draw_piano_keys(screen, num_keys):
        key_width = screen.get_width() / num_keys
        key_height = 5.5  # Adjust the height as needed
        key_colors = [WHITE, BLACK, WHITE, WHITE, BLACK, WHITE, BLACK, WHITE, WHITE, BLACK, WHITE, BLACK] * (num_keys // 12)
        key_colors += key_colors[:4]  # Extend with the first 4 colors to fill the remaining 4 keys

        for i, color in enumerate(key_colors):
            key_x = i * key_width
            key_rect = pygame.Rect(key_x, screen.get_height() - key_height, key_width, key_height)
            pygame.draw.rect(screen, color, key_rect)

    def load_piano_samples():
        batch_file_commands = ""
        for i in range(21, 109):
            #curr_path = AUDIO_SAMPLES_GENERAL_PATH + str(i) + "/" + SAMPLEFILE_FRONT_TAG + str(i) + SAMPLEFILE_END_TAG
            #curr_path = script_dir + "/resources/" + SAMPLEFILE_FRONT_TAG + str(i) + SAMPLEFILE_END_TAG
            #curr_path = "\\_internal\\resources\\resources\\" + SAMPLEFILE_FRONT_TAG + str(i) + SAMPLEFILE_END_TAG
            relative_path = "resources\\" + SAMPLEFILE_FRONT_TAG + str(i) + SAMPLEFILE_END_TAG
            # Get the absolute path of the current directory    
            current_directory = os.path.dirname(__file__)
            print("current_directory=" + current_directory )
            # Construct the absolute path by joining the current directory with the relative path
            absolute_path = os.path.join(current_directory, relative_path)
            print("absolute_path=" + absolute_path)
            sound = pygame.mixer.Sound(absolute_path)
            sounds.append(sound)
            #create a batch file to copy those files to a resource folder in the python script
            #batch_file_commands = batch_file_commands + "copy " + "\"" + curr_path + "\" \"" + script_dir + "\\resources\\" + SAMPLEFILE_FRONT_TAG + str(i) + SAMPLEFILE_END_TAG + "\"\n" 
        #active
        print("number of loaded sounds:" + str(len(sounds)) )
        #print(batch_file_commands)
        #with open("file.txt", "a") as file:
         #   file.write(batch_file_commands)

    def get_piano_rectangle_number(x_coord):
        i = 0
        #print("x_coord=" + str(x_coord))
        #print(piano_rectangles_left_x_coordinates[1])
        for rect_left_x in piano_rectangles_left_x_coordinates:
            if rect_left_x > x_coord:
                print("rectangle contacted corresponds to nn:" + str(i + 20) +". left edge of next key==" + str(rect_left_x) + " curr ball center at " + str(x_coord))
                return_value = i - 1
                if return_value < 0:
                    return_value = 0
                elif return_value > 87:
                    return_value = 87
                return return_value
            i += 1
        return 87 #we return the highest note because it means the logic inside the for loop failed due to it being the top note
        
    class Circle:
        def __init__(self, screen, number):
            self.screen = screen
            self.number = number  # Unique number associated with each circle
            self.radius = screen.get_width() // 120
            self.x = 640
            self.y = 360
            self.velocity_y = 0
            self.velocity_x = 0
            if self.velocity_x > screen.get_width() - 1:
                self.velocity_x = screen.get_width() - 1
            self.gravity = vertical_motion_push_increment_value
            self.color = WHITE  # Initial color is white #red color means the ball is selected
            self.font = pygame.font.SysFont(None, self.radius * 4)
            self.selected = False

        def handle_floor_collision(self, sound):
            global piano_note_duration_ms
            # Check if the ball has collided with the bottom
            if self.y + self.radius >= self.screen.get_height():
                # Reverse the velocity - that's all we have to do - this way the circle will return to the same height it was released from.
                self.velocity_y = -self.velocity_y + vertical_motion_push_increment_value
                start_pos = (self.x,screen.get_height())
                end_pos = (self.x, screen.get_height() - 100)
                pygame.draw.line(screen, GREEN, start_pos, end_pos, 2)

                rectnum = get_piano_rectangle_number(self.x)
                #print(rectnum)
                sounds[rectnum].play(maxtime=piano_note_duration_ms)
                
                #write to output file   
                #               N       ST                      DUR     NN                  VEL     VELOFF,ks,ksd,rt,   skip,skip,skip      channel   
                out_file.write(f"N,"    f"{frame_number/fps*1000},"  f"60,"  f"{rectnum+21},"    f"80,"  f"11,,,0,"          f"asdf,asdf,skip,"  f"{self.number}\n")
                #sounds[rectnum].fadeout(2000) # see chatGPT code at the bottom for reference for how to do the fade out in the game.
                
        def handle_wall_collision(self):
            # Check if the circle contacts the left or right wall
            if self.x - self.radius <= 0 or self.x + self.radius >= self.screen.get_width():
                # Reverse the horizontal velocity
                self.velocity_x = -self.velocity_x

        def update(self):
            # Update position based on velocity
            self.y += self.velocity_y
            self.x += self.velocity_x

            # Apply gravity
            self.velocity_y += self.gravity

            # Handle collision with the bottom
            self.handle_floor_collision(sound)
            self.handle_wall_collision()
            
        def draw(self):
            global mouse_text_font
            # Draw the circle
            pygame.draw.circle(self.screen, self.color, (self.x, self.y), self.radius)

            # Draw the number on the circle's surface
            number_surface = self.font.render(str(self.number), True, (0, 0, 0))  # Black color
            number_rect = number_surface.get_rect(center=(self.x, self.y))  # Center the number on the circle
            self.screen.blit(number_surface, number_rect)
            if about_to_spawn_a_circle:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                text_surface = mouse_text_font.render(f"{create_this_circle}:{mouse_x}, {mouse_y}", True, WHITE)
                text_rect = text_surface.get_rect()
                text_rect.topleft = (mouse_x + 10, mouse_y)  # Position the text next to the mouse cursor
                # Blit the text onto the screen
                screen.blit(text_surface, text_rect)
                
        def toggle_ball_color(self):
            # Toggle the color of the ball between red and white
            self.color = RED if self.color == WHITE else WHITE
            if self.color == RED:
                self.selected = True
            else:
                self.selected = False
                
    def change_piano_note_duration(duration_delta_value):
        global piano_note_duration_ms
        piano_note_duration_ms += duration_delta_value
        if piano_note_duration_ms <= 0:
            piano_note_duration_ms = 1
        print("piano_note_duration_ms==" + str(piano_note_duration_ms))
        
    def create_new_circle():
        global create_this_circle
        global curr_mouse_pos_x
        global curr_mouse_pos_y
        pygame.mouse.set_cursor(pygame.cursors.arrow)  #resets the shape of the mouse cursor
        #print(LEFT_BUTTON)
        #print("event.button == " + str(event.button) + " create_this_circle=" + str(create_this_circle) )
        if create_this_circle != -1:  # we are assuming that the global variable has been set to the desired circle number
            # Create a new Circle instance at the mouse click position
            new_circle = Circle(screen, create_this_circle)
            new_circle.x = curr_mouse_pos_x
            new_circle.y = curr_mouse_pos_y  # Set circle position to mouse click position
            circles.append(new_circle)
            create_this_circle = -1
            print("after creating the circle, create_this_circle=" + str(create_this_circle))

    def remove_selected_circle():
        i = 0
        for circle in circles:
            if circle.selected:
                circles.pop(i)
                print("circle removed-" + str(circle.number))
            i += 1
            
    # Set up the display
    screen = pygame.display.set_mode((curr_screen_width, curr_screen_height), pygame.RESIZABLE)
    pygame.display.set_caption(f"{app_name} {app_version}. Recording to {curr_output_file_path_no_ext}. Press r to start a new recording. {win_title_tag}")

    circle = Circle( screen, 1 )
    # Create the circle objects
    circles = [circle] #space for nine circles
    print(circles[0].number)
    # Clock for controlling FPS
    clock = pygame.time.Clock()
    load_piano_samples()
    # Frame counter
    frame_number = 0

    mouse_text_font = pygame.font.SysFont(None, 24)

    # Game loop
    running = True
    create_this_circle = -1
    curr_mouse_pos_x = -1
    curr_mouse_pos_y = -1
    about_to_spawn_a_circle = False
    piano_note_duration_ms = default_piano_note_duration_ms
    fps = default_fps
    
    while running:
        for event in pygame.event.get():
        
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.VIDEORESIZE: 
                # first check to see if any balls are positioned outside of the new windows dimensions
                print(f"New Window Size Attempt: {event.w}x{event.h}")
                if is_any_ball_outside_screen_dimensions(screen, circles):
                    screen = pygame.display.set_mode((curr_screen_width, curr_screen_height), pygame.RESIZABLE)
                else:
                    screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                    curr_screen_width = event.w
                    curr_screen_height = event.h
                    piano_rectangle_width = event.w / NUM_PIANO_RECTANGLES
                    piano_rectangles_left_x_coordinates = [i * piano_rectangle_width for i in range(NUM_PIANO_RECTANGLES)]
                    for circle in circles:
                        circle.screen = screen
                    
            elif event.type == pygame.KEYDOWN:
                mods = pygame.key.get_mods()
                if event.key == pygame.K_ESCAPE:
                    if on_quit():
                        running = False
                # number row         
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9]:
                    circle_number = int(chr(event.key))  # Convert key to circle number
                    print("A number event key was pressed:" + str(circle_number))
                    # Find the corresponding circle (if it exists) and select it if unselected and deselect it if selected
                    circle_found = False
                    
                    for circle in circles:
                        if circle.number == circle_number:
                            circle_found = True
                            circle.toggle_ball_color()  # Toggle the color of the ball which also toggles the selected flag
                            if circle.selected:
                                print("circle number " + str(circle.number) + "has been selected. create_this_circle=" + str(create_this_circle) )
                            else:
                                print("circle number " + str(circle.number) + "has been unselected.  create_this_circle=" + str(create_this_circle))                        
                                
                    if circle_found == False:
                        create_this_circle = circle_number
                        #active
                        print("The cursor should change to diamond. create_this_circle=" + str(create_this_circle))
                        # Change mouse cursor to represent the selected circle
                        pygame.mouse.set_cursor(pygame.cursors.diamond)  # Change cursor to a diamond shape
                        about_to_spawn_a_circle = True
                        
                # letters (alphabetical)
                elif event.key == pygame.K_a:
                    print("a pressed")
                elif event.key == pygame.K_b:
                    print("b pressed")
                elif event.key == pygame.K_c:
                    print("c pressed")
                elif event.key == pygame.K_d:
                    print("d pressed")
                elif event.key == pygame.K_e:
                    print("e pressed")
                elif event.key == pygame.K_f:
                    print("f pressed")
                elif event.key == pygame.K_g:
                    print("g pressed")
                    
                elif event.key == pygame.K_r:
                    print("r pressed")
                    save_and_restart_recording()
                    
                # Arrows
                elif event.key == pygame.K_RIGHT:
                    curr_push_increment_value = side_motion_push_increment_value
                    if mods & pygame.KMOD_SHIFT:                        
                        curr_push_increment_value = curr_push_increment_value * side_multiplier
                        print(f"shift is held down: curr_push_increment_value={curr_push_increment_value}")
                    for circle in circles:
                        if circle.selected:
                            circle.velocity_x += curr_push_increment_value  # Increase velocity of control circle
                            print("moving circle No" + str(circle.number) )                               
                            
                elif event.key == pygame.K_LEFT:
                    curr_push_increment_value = side_motion_push_increment_value
                    if mods & pygame.KMOD_SHIFT:                        
                        curr_push_increment_value = curr_push_increment_value * side_multiplier
                        print(f"shift is held down: curr_push_increment_value={curr_push_increment_value}")
                    for circle in circles:
                        if circle.selected:
                            circle.velocity_x -= curr_push_increment_value  # Decrease velocity of control circle
                            print("moving circle No" + str(circle.number) )
                            
                elif event.key == pygame.K_UP:
                    curr_push_increment_value = vertical_motion_push_increment_value
                    if mods & pygame.KMOD_SHIFT:                        
                        curr_push_increment_value = curr_push_increment_value * vertical_multiplier
                        print(f"shift is held down: curr_push_increment_value={curr_push_increment_value}")
                    for circle in circles:
                        if circle.selected:
                            if circle.velocity_y != 0:
                                circle.velocity_y += (abs(circle.velocity_y) / circle.velocity_y) * curr_push_increment_value  # Decrease velocity of control circle
                        else:
                            if curr_mouse_pos_x != -1:
                                pygame.mouse.set_pos( curr_mouse_pos_x, curr_mouse_pos_y - 1)
                            
                elif event.key == pygame.K_DOWN:
                    curr_push_increment_value = vertical_motion_push_increment_value
                    if mods & pygame.KMOD_SHIFT:                        
                        curr_push_increment_value = curr_push_increment_value * vertical_multiplier
                        print(f"shift is held down: curr_push_increment_value={curr_push_increment_value}")
                    for circle in circles:
                        if circle.selected:
                            if circle.velocity_y != 0:
                                circle.velocity_y -= (abs(circle.velocity_y) / circle.velocity_y) * curr_push_increment_value  # Decrease velocity of control circle                            
                        else:
                            if curr_mouse_pos_x != -1:
                                    pygame.mouse.set_pos( curr_mouse_pos_x, curr_mouse_pos_y + 1)
                #return
                elif event.key == pygame.K_RETURN:
                    create_new_circle()
                    about_to_spawn_a_circle = False
                    
                    
                # numpad
                elif event.key == pygame.K_KP_PLUS and mods & pygame.KMOD_CTRL:
                    fps += 1
                    print("fps" + str(fps))
                    
                elif event.key == pygame.K_KP_MINUS and mods & pygame.KMOD_CTRL:
                    fps -= 1
                    print("fps" + str(fps))
                    
                elif event.key == pygame.K_KP_PLUS and mods & pygame.KMOD_SHIFT:
                    fps += 0.01
                    print("fps" + str(fps))
                    
                elif event.key == pygame.K_KP_MINUS and mods & pygame.KMOD_SHIFT:
                    fps -= 0.01
                    print("fps" + str(fps))
                    
                elif event.key == pygame.K_KP_PLUS:
                    change_piano_note_duration(100)                
                    
                elif event.key == pygame.K_KP_MINUS:
                    change_piano_note_duration(-100)
                    
                elif event.key == pygame.K_DELETE:
                    remove_selected_circle()
             
             
            elif event.type == pygame.KEYUP:
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9]:
                    print("keyup")# Restore default arrow cursor
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                create_new_circle()
                about_to_spawn_a_circle = False
                
            elif event.type == pygame.MOUSEMOTION:
                curr_mouse_pos_x, curr_mouse_pos_y = event.pos
                print(event.pos)
                
        # Redraw the screen
        screen.fill(ORANGE)
        draw_piano_keys(screen, NUM_PIANO_RECTANGLES)
        for circle in circles:
            circle.update()
            circle.draw()
        pygame.display.flip()
        clock.tick(fps)

        # Increment frame number
        frame_number += 1
        # end of the game running loop
    #

    # Quit Pygame
    out_file.write(f"R,{frame_number/fps*1000},0,,,,,,0\n")
    out_file.close()
    print(f"{curr_output_file_path_no_ext}.csv saved")
    quantize_csv.quantize_csv(f"{curr_output_file_path_no_ext}.csv", 
                 ev_type_col_index=1, 
                 offset_event_id="N", 
                 start_time_col_idx=2, 
                 tempo_beats_per_minute=120, 
                 subdivision=12, 
                 tempo_output_column_idx=14,
                 quantization_filter=[1,0,0,1,1,0,1,0,1,1,0,0])
    print(f"{curr_output_file_path_no_ext} quantized")             
    convert_csv_to_mid.convert_csv_to_mid(f"{curr_output_file_path_no_ext}-120bpm12div.csv", ticks_per_beat_midi_resolution=840)
    print(f"{curr_output_file_path_no_ext} converted to midi")             
    
    pygame.quit()
    sys.exit()

except Exception as e:
    # Print the exception traceback to the console
    traceback.print_exc()
    # Wait for user input to keep the console window open
    input("Press Enter to exit...")
    
    

'''
# Load the audio file
sound = pygame.mixer.Sound("audio_file.wav")

# Play the audio file
channel = sound.play()

# Define variables for fade-out effect
fade_duration = 2000  # Fade-out duration in milliseconds
fade_start_time = pygame.time.get_ticks()  # Get the current time in milliseconds

# Main loop
running = True
while running:
   ...
    # Check if it's time to fade out the audio
    current_time = pygame.time.get_ticks()
    elapsed_time = current_time - fade_start_time
    if elapsed_time >= fade_duration:
        channel.fadeout(1000)  # Fade out over 1 second
        # You can also stop the fade effect by uncommenting the following line
        # channel.stop()
    
    # Update the display and maintain the frame rate
    pygame.display.flip()
    pygame.time.Clock().tick(60)

'''