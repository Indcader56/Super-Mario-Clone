import os
import ast

os.environ["SDL_HINT_RENDER_SCALE_QUALITY"] = "1"

import pygame
import random
import math

# Original size is 256x240 new is 768x720
screen_width = 256
screen_height = 240

pygame.init()
screen = pygame.display.set_mode((screen_width,screen_height), pygame.RESIZABLE | pygame.SCALED)
pygame.display.set_caption("Super Mario Clone")
clock = pygame.time.Clock()

font = pygame.font.Font("Super Mario Bros. NES.ttf",8)

block_sheet = pygame.image.load("assents.png")

mario_sheet = pygame.image.load("mario.png")

# Used for spritesheets and animation (Credits to Coding with Russ)
def get_image(sheet, frame_x, frame_y, width, height, scale_x, scale_y, color):
	image = pygame.Surface((width, height), pygame.SRCALPHA)
	image.blit(sheet, (0,0), ((frame_x* width),(frame_y* height), width, height))
	image = pygame.transform.scale(image, (width * scale_x, height * scale_y))
	image.set_colorkey(color)

	return image

def get_player_indexes(player_x, player_y, tile_size):
	# Variables to define the block index that the feet inhabit
	player_index_x_feet_one = math.floor((player_x+3)/tile_size)
	player_index_x_feet_two = math.floor((player_x+12)/tile_size)

	player_index_y_feet = math.floor((math.ceil(player_y)+15)/tile_size)-2

	# Variables to define the block index that the head inhabit
	player_index_x_head_one = math.floor((player_x+5)/tile_size)
	player_index_x_head_two = math.floor((player_x+10)/tile_size)

	player_index_y_head = math.floor(player_y/tile_size)-2

	# Variables to define the block index that the front(right) side of the sprite inhabits
	player_index_y_side_one = math.floor((player_y+3)/tile_size)-2
	player_index_y_side_two = math.floor((player_y+12)/tile_size)-2

	player_index_x_front = math.floor((math.ceil(player_x)+13)/tile_size)

	player_index_x_back = math.floor((player_x+2)/tile_size)

	return (player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back)


# The size of one individual tile
tile_size = 16

# The size of the actual game world (not including the ui and in tiles)
game_size_x = 16
game_size_y = 13

# The total size of the screen (in tiles)
screen_size_x = int(game_size_x)
screen_size_y = int(game_size_y + 2)


# Level data
level_size_x = 256
level_size_y = int(game_size_y)

level_data = [[0 if y < 11 else 2 for x in range(level_size_x)] for y in range(level_size_y)]
# Camera position
camera_x = 0
camera_vel_x = 0

# Player data and key data
player_x = 0
player_y = 48

player_vel_x = 0
player_vel_y = 0

# -480
player_acc_x = 200

# Gravity changes 
player_acc_y = 480

friction = 120


d_pressed = False
a_pressed = False
space_pressed = False
shift_pressed = False
left_click = False

jump = False

direction = 1


# Grabs all the images from the spritesheet beforehand
image_list = [get_image(block_sheet, i,0,tile_size,tile_size,1,1,None).convert_alpha() for i in range(13)]

# Grabs all the mario images and splits them into a list
mario_list = [get_image(mario_sheet, i,0,tile_size,tile_size,1,1,None).convert_alpha() for i in range(7)]

selected_tile = 0

frame = 0

player_state = "Idle"

states = {
	"Idle": (mario_list[0],),
	"Jumping": (mario_list[1],),
	"Running": (mario_list[2],mario_list[3],mario_list[4]),
	"Turning": (mario_list[5],),
	"Dead": (mario_list[6],)
}

# Wile variable allows the player to jump even if the player just got off the block
wile = 0

wile_jump = 0

text = font.render("Hello", True, (255,255,255))

while True:
	# Grabs the mouse x and y
	mouse_x = pygame.mouse.get_pos()[0]
	mouse_y = pygame.mouse.get_pos()[1]

	past_player_x = float(player_x)
	past_player_y = float(player_y)

	dt = clock.tick(60)/1000

	# Stops the delta time from accumlating while moving/scaling the window
	dt = min(dt, 0.05)

	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			pygame.quit()
		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_d:
				d_pressed = True
			if event.key == pygame.K_a:
				a_pressed = True
			if event.key == pygame.K_e:
				selected_tile += 1
			if event.key == pygame.K_q:
				selected_tile -= 1
			if event.key == pygame.K_SPACE:
				# If the player is not jumping and the wile variable is greater than zero then a jump happens
				# otherwise the wile jump variable is set to 10 and a jump is allowed if wile is still greater than
				# zero and mario is now on the floor
				if (jump == False and wile > 0):
					space_pressed = True
					jump = True
					player_vel_y = -(130 + abs(player_vel_x/10))
				else:
					wile_jump = 10
			if event.key == pygame.K_r:
				player_x = 0
				player_y = 0
				camera_x = 0
				camera_vel_x = 0 
				player_vel_x = 0
				player_vel_y = 0	
			if event.key == pygame.K_LSHIFT:
				shift_pressed = True

			if event.key == pygame.K_1:
				try:
					level_name = input("Please enter a name to save this level to ")
					with open(level_name, "w") as file:
						file.write(str(level_data) + "\n")
						file.write(str(level_size_x))
				except:
					print("frick")
			if event.key == pygame.K_2:
				try:
					level_name = input("Please enter a name to load in a level ")
					with open(level_name, "r") as file:
						level_data = ast.literal_eval(file.readline())
						level_size_x = int(file.readline())
						
				except:
					print("frick")

		if event.type == pygame.KEYUP:
			if event.key == pygame.K_d:
				d_pressed = False
			if event.key == pygame.K_a:
				a_pressed = False
			if event.key == pygame.K_SPACE:
				space_pressed = False
			if event.key == pygame.K_LSHIFT:
				shift_pressed = False

		if event.type == pygame.MOUSEBUTTONDOWN:
			left_click = True
		if event.type == pygame.MOUSEBUTTONUP:
			left_click = False

	# Brings the wile variables down every frame
	wile -= 1
	if wile < 0:
		wile = 0

	wile_jump -= 1
	if wile_jump < 0:
		wile_jump = 0

	# Allows the user to jump even if they hit the space bar a little early while falling
	if wile_jump > 0:
		if (jump == False and wile > 0):
			space_pressed = True
			jump = True
			player_vel_y = -(130 + abs(player_vel_x/10))

	if space_pressed and not player_vel_y > 0:
		player_acc_y = 160
	elif player_state == "Dead":
		player_acc_y = 300
	else:
		player_acc_y = 1440


	# Player physics along the x axis
	# Only update the position
	player_x += player_vel_x * dt

	camera_x += camera_vel_x * dt

	# Player physics along the y axis
	player_vel_y += player_acc_y * dt

	player_y += player_vel_y * dt


	# Moves the player to the left or right if pressing/holding a button
	if not player_state == "Dead":
		if d_pressed:

			# When walking, mario will turn around immediatly but when any faster he will have to slow himself down
			if player_vel_x < 0 and player_vel_x >= -90:
				player_vel_x = 0
			else:
				player_vel_x += player_acc_x * dt

		if a_pressed:

			# When walking, mario will turn around immediatly but when any faster he will have to slow himself down
			if player_vel_x > 0 and player_vel_x <= 90:
				player_vel_x = 0
			else:
				player_vel_x -= player_acc_x * dt


	# Friction calculations
	if not player_state == "Dead":
		if not jump:
			if not d_pressed and not a_pressed:
				if player_vel_x > 0:
					player_vel_x -= friction * dt
				if player_vel_x < 0:
					player_vel_x += friction * dt
				if player_vel_x < (friction * dt) and player_vel_x > -(friction * dt):
					player_vel_x = 0
		
		#Keeps the player at a max speed
		if not jump:
			if shift_pressed:
				if player_vel_x > 150:
					player_vel_x = 150
				if player_vel_x < -150:
					player_vel_x = -150
			else:
				if player_vel_x > 90:
					player_vel_x = 90
				if player_vel_x < -90:
					player_vel_x = -90

		else:
			if player_vel_x > 150:
				player_vel_x = 150
			elif player_vel_x < -150:
				player_vel_x = -150
			elif player_vel_x > 90:
				player_vel_x = 90
			elif player_vel_x < -90:
				player_vel_x = -90

	if player_x > ((screen_size_y*tile_size)/2)-(tile_size/2) and player_x < ((level_size_x*tile_size)-((game_size_x*tile_size)/2))-(tile_size/2):
		camera_vel_x = float(player_vel_x)

	# Changes the direction of the player based on which direction is he accelerating
	if not jump:
		if player_vel_x < -2:
			direction = 0
		elif player_vel_x > 2:
			direction = 1

	# Places blocks with the left click button
	if left_click:
		try:
			if not math.floor(mouse_y/tile_size)-(screen_size_y-game_size_y) < 0:
				level_data[math.floor(mouse_y/tile_size)-(screen_size_y-game_size_y)][math.floor((mouse_x+(camera_x))//tile_size)] = selected_tile
		except IndexError:
			print("oops! Better fix that...")

	# Camera bounds
	if camera_x < 0:
		camera_x = 0
	if camera_x > (level_size_x*tile_size)-(game_size_x*tile_size):
		camera_x = (level_size_x*tile_size)-(game_size_x*tile_size)

	if player_x < 0:
		player_x = 0
	if player_x > (level_size_x*tile_size)-tile_size:
		player_x = (level_size_x*tile_size)-tile_size


	# Messed up collision logic

	# Calls to the function to set all the indexes to the proper values based off the current position of the player, this is done every time a collision is resolved
	player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size)

	if not player_state == "Dead":
		if not player_index_y_feet >= game_size_y:

			# y-axis collision
			if not player_index_y_head <= -1 or player_index_y_feet == 0:
				if level_data[player_index_y_feet][player_index_x_feet_one] != 0 or level_data[player_index_y_feet][player_index_x_feet_two] != 0:
					jump = False
					wile = 10
					player_y = ((player_index_y_head+2)*tile_size)

					# Only fixes player velocity if the player is acclerating towards the block itself
					if player_vel_y > 0:
						player_vel_y = 0

					player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size)


			if not player_index_y_head <= -1:

				if level_data[player_index_y_head][player_index_x_head_one] != 0 or level_data[player_index_y_head][player_index_x_head_two] != 0:

					player_y = ((player_index_y_feet+2)*tile_size)

					# Only fixes player velocity if the player is acclerating towards the block itself
					if player_vel_y < 0:
						player_vel_y = 0

					player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size)


				# x-axis collision


				if level_data[player_index_y_side_one][player_index_x_front] != 0 or level_data[player_index_y_side_two][player_index_x_front] != 0:
					player_x = (player_index_x_back*tile_size)+2
					if player_vel_x >= 0:
						player_vel_x = 0

					if player_x > ((screen_size_y*tile_size)/2)-(tile_size/2) and player_x < ((level_size_x*tile_size)-((game_size_x*tile_size)/2))-(tile_size/2):
						camera_x = ((player_index_x_back*tile_size)+2)-((screen_size_x*tile_size)/2)+tile_size
						if player_vel_x >= 0:
							camera_vel_x = 0

					player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size)



				if level_data[player_index_y_side_one][player_index_x_back] != 0 or level_data[player_index_y_side_two][player_index_x_back] != 0:
					player_x = (player_index_x_front*tile_size)-2

					if player_vel_x <= 0:
						player_vel_x = 0

					if player_x > ((screen_size_y*tile_size)/2)-(tile_size/2) and player_x < ((level_size_x*tile_size)-((game_size_x*tile_size)/2))-(tile_size/2):
						camera_x = ((player_index_x_front*tile_size)-2)-((screen_size_x*tile_size)/2)+tile_size

						if player_vel_x <= 0:
							camera_vel_x = 0

					player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size)



	if selected_tile > len(image_list)-2:
		selected_tile = 0
	if selected_tile < 0:
		selected_tile = len(image_list)-2

	camera_screen_x = math.floor((camera_x)/(tile_size*game_size_x))

	# Rendering

	screen.fill((0,100,255))

	# Screen A
	for tile_y in range(13):
		for tile_x in range(16):
			if level_data[tile_y][tile_x+(game_size_x*camera_screen_x)] != 0:
				tile = image_list[level_data[tile_y][tile_x+(game_size_x*camera_screen_x)]]
				screen.blit(tile, (((tile_x*tile_size)-(camera_x))+(camera_screen_x*(tile_size*game_size_x)),(tile_y*tile_size)+((screen_size_y-game_size_y)*tile_size)))

	# Screen B (offsetted one screen length to the right)
	if not camera_screen_x == (level_size_x/game_size_x)-1:
		for tile_y in range(13):
			for tile_x in range(16):
				if level_data[tile_y][tile_x+(game_size_x*camera_screen_x)+game_size_x] != 0:
					tile = image_list[level_data[tile_y][tile_x+(game_size_x*camera_screen_x)+game_size_x]]
					screen.blit(tile, (((tile_x*tile_size)-(camera_x))+(camera_screen_x*(tile_size*game_size_x))+(tile_size*game_size_x),(tile_y*tile_size)+((screen_size_y-game_size_y)*tile_size)))

	# Determines the state of the player
	if not player_state == "Dead":
		if jump:
			player_state = "Jumping"
		elif player_vel_x > 0 and a_pressed or player_vel_x < 0 and d_pressed:
			player_state = "Turning"
		elif round(abs(player_vel_x)) > 5:
			player_state = "Running"
		else:
			player_state = "Idle"

	if player_y > (screen_size_y*tile_size) and not player_state == "Dead":
		player_state = "Dead"
		player_vel_y = -270
		player_vel_x = 0
		camera_vel_x = 0

	#Player Sprite
	frame += dt * (round(abs(player_vel_x/10))+1)
	if math.floor(frame) > len(states[player_state])-1:
		frame = 0

	if direction == 1:
		screen.blit(states[player_state][math.floor(frame)],(((player_x-camera_x)),((player_y))))
	else:
		screen.blit(pygame.transform.flip(states[player_state][math.floor(frame)],True,False),(((player_x-camera_x)),((player_y))))
	

	# Mouse placement thing
	if round((mouse_y-(tile_size/2))/tile_size)*tile_size > tile_size*((screen_size_y-game_size_y)-1):
		screen.blit(image_list[selected_tile],((round((mouse_x-(tile_size/2))/tile_size)*tile_size)-((camera_x-(round(camera_x/tile_size)*tile_size))),round((mouse_y-(tile_size/2))/tile_size)*tile_size))
		screen.blit(image_list[-1],((round((mouse_x-(tile_size/2))/tile_size)*tile_size)-((camera_x-(round(camera_x/tile_size)*tile_size))),round((mouse_y-(tile_size/2))/tile_size)*tile_size))

	screen.blit(text, (0,48))

	pygame.display.flip()
