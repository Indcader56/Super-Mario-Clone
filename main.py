import pygame
import random
import math

# Original size is 256x240 new is 768x720
screen_width = 768
screen_height = 720

pygame.init()
screen = pygame.display.set_mode((screen_width,screen_height))
pygame.display.set_caption("Super Mario Clone")
clock = pygame.time.Clock()

block_sheet = pygame.image.load("assents.png")

# Used for spritesheets and animation (Credits to Coding with Russ)
def get_image(sheet, frame_x, frame_y, width, height, scale_x, scale_y, color):
	image = pygame.Surface((width, height), pygame.SRCALPHA)
	image.blit(sheet, (0,0), ((frame_x* width),(frame_y* height), width, height))
	image = pygame.transform.scale(image, (width * scale_x, height * scale_y))
	image.set_colorkey(color)

	return image

def get_player_indexes(player_x, player_y, tile_size_x, tile_size_y):
	# Variables to define the block index that the feet inhabit
	player_index_x_feet_one = math.floor((player_x+3)/tile_size_x)
	player_index_x_feet_two = math.floor((player_x+12)/tile_size_x)

	player_index_y_feet = math.floor((math.ceil(player_y)+15)/tile_size_y)-2

	# Variables to define the block index that the head inhabit
	player_index_x_head_one = math.floor((player_x+5)/tile_size_x)
	player_index_x_head_two = math.floor((player_x+10)/tile_size_x)

	player_index_y_head = math.floor(player_y/tile_size_y)-2

	# Variables to define the block index that the front(right) side of the sprite inhabits
	player_index_y_side_one = math.floor((player_y+3)/tile_size_y)-2
	player_index_y_side_two = math.floor((player_y+12)/tile_size_y)-2

	player_index_x_front = math.floor((player_x+13)/tile_size_x)

	player_index_x_back = math.floor((player_x+2)/tile_size_x)

	return (player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back)

# The size of one individual tile
tile_size_x = 16
tile_size_y = 16

# The size of the actual game world (not including the ui and in tiles)
game_size_x = 16
game_size_y = 13

# The total size of the screen (in tiles)
screen_size_x = int(game_size_x)
screen_size_y = int(game_size_y + 2)

# The size of a tile when accounting for the screen size
scaled_tile_size_x = screen_width/screen_size_x
scaled_tile_size_y = screen_height/screen_size_y


# The scale x and y components for the tiles to properly fit a tile onto the screen
tile_scale_x = scaled_tile_size_x/tile_size_x
tile_scale_y = scaled_tile_size_y/tile_size_y

# Level data
level_size_x = 256
level_size_y = int(game_size_y)

level_data = [[0 if y < 11 else 2 for x in range(level_size_x)] for y in range(level_size_y)]

# Camera position
camera_x = 0

# Player data and key data
player_x = 0
player_y = 48

player_vel_y = 0

# -480
player_acc_y = 480

d_pressed = False
a_pressed = False
left_click = False


# Grabs all the images from the spritesheet beforehand
image_list = [get_image(block_sheet, i,0,tile_size_x,tile_size_y,tile_scale_x,tile_scale_y,None).convert_alpha() for i in range(14)]
selected_tile = 0

while True:
	# Grabs the mouse x and y
	mouse_x = pygame.mouse.get_pos()[0]
	mouse_y = pygame.mouse.get_pos()[1]

	past_player_x = float(player_x)
	past_player_y = float(player_y)

	dt = clock.tick(60)/1000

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
			if event.key == pygame.K_SPACE and player_vel_y == 0:
				player_vel_y -= 228
		if event.type == pygame.KEYUP:
			if event.key == pygame.K_d:
				d_pressed = False
			if event.key == pygame.K_a:
				a_pressed = False
		if event.type == pygame.MOUSEBUTTONDOWN:
			left_click = True
		if event.type == pygame.MOUSEBUTTONUP:
			left_click = False


	# Player physics along the y axis
	player_vel_y += player_acc_y * dt

	player_y += player_vel_y * dt

	

	if d_pressed:
		if player_x*tile_scale_x > (screen_width//3):
			camera_x += 1
		player_x += 1

	if a_pressed:
		if player_x*tile_scale_x > (screen_width//3):
			camera_x -= 1
		player_x -= 1


	if left_click:
		try:
			if not math.floor(mouse_y/scaled_tile_size_y)-(screen_size_y-game_size_y) < 0:
				level_data[math.floor(mouse_y/scaled_tile_size_y)-(screen_size_y-game_size_y)][math.floor((mouse_x+(camera_x*tile_scale_x))//scaled_tile_size_x)] = selected_tile
		except IndexError:
			print("oops! Better fix that...")

	# Camera bounds
	if camera_x < 0:
		camera_x = 0
	if camera_x > (level_size_x*tile_size_x)-(game_size_x*tile_size_x):
		camera_x = (level_size_x*tile_size_x)-(game_size_x*tile_size_x)

	# Messed up collision logic


	# Got rid of this because I realized we need to update the index values after resolving a possible collision
	"""
	# Variables to define the block index that the feet inhabit
	player_index_x_feet_one = math.floor((player_x+3)/tile_size_x)
	player_index_x_feet_two = math.floor((player_x+12)/tile_size_x)

	player_index_y_feet = math.floor((math.ceil(player_y)+15)/tile_size_y)-2

	# Variables to define the block index that the head inhabit
	player_index_x_head_one = math.floor((player_x+5)/tile_size_x)
	player_index_x_head_two = math.floor((player_x+10)/tile_size_x)

	player_index_y_head = math.floor(player_y/tile_size_y)-2

	# Variables to define the block index that the front(right) side of the sprite inhabits
	player_index_y_side_one = math.floor((player_y+3)/tile_size_y)-2
	player_index_y_side_two = math.floor((player_y+12)/tile_size_y)-2

	player_index_x_front = math.floor((player_x+13)/tile_size_x)

	player_index_x_back = math.floor((player_x+2)/tile_size_x)
	"""

	# Calls to the function to set all the variables to the proper indexes, this is done every time a collision is resolved
	player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size_x,tile_size_y)


	if not player_index_y_feet >= game_size_y:

		# y-axis collision
		if not player_index_y_head <= -1 or player_index_y_feet == 0:
			if level_data[player_index_y_feet][player_index_x_feet_one] != 0 or level_data[player_index_y_feet][player_index_x_feet_two] != 0:
				player_y = ((player_index_y_head+2)*tile_size_y)
				player_vel_y = 0

				player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size_x,tile_size_y)


		if not player_index_y_head <= -1:

			if level_data[player_index_y_head][player_index_x_head_one] != 0 or level_data[player_index_y_head][player_index_x_head_two] != 0:
				player_y = ((player_index_y_feet+2)*tile_size_y)
				player_vel_y = 0

				player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size_x,tile_size_y)



			# x-axis collision
			if level_data[player_index_y_side_one][player_index_x_front] != 0 or level_data[player_index_y_side_two][player_index_x_front] != 0:
				player_x = (player_index_x_back*tile_size_x)+2

				if player_x*tile_scale_x > (screen_width//3):
					camera_x -= 1

				player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size_x,tile_size_y)



			if level_data[player_index_y_side_one][player_index_x_back] != 0 or level_data[player_index_y_side_two][player_index_x_back] != 0:
				player_x = (player_index_x_front*tile_size_x)-2

				if player_x*tile_scale_x > (screen_width//3):
					camera_x += 1

				player_index_x_feet_one,player_index_x_feet_two,player_index_y_feet,player_index_x_head_one,player_index_x_head_two,player_index_y_head,player_index_y_side_one,player_index_y_side_two,player_index_x_front,player_index_x_back = get_player_indexes(player_x,player_y,tile_size_x,tile_size_y)




	if selected_tile > len(image_list)-3:
		selected_tile = 0
	if selected_tile < 0:
		selected_tile = len(image_list)-3

	camera_screen_x = math.floor((camera_x*tile_scale_x)/(scaled_tile_size_x*game_size_x))

	# Rendering

	screen.fill((0,100,255))

	# Screen A
	for tile_y in range(13):
		for tile_x in range(16):

			tile = image_list[level_data[tile_y][tile_x+(game_size_x*camera_screen_x)]]
			screen.blit(tile, (((tile_x*scaled_tile_size_x)-(camera_x*tile_scale_x))+(camera_screen_x*(scaled_tile_size_x*game_size_x)),(tile_y*scaled_tile_size_y)+((screen_size_y-game_size_y)*scaled_tile_size_y)))
			#if tile_y == player_index_y and tile_x == player_index_x: # TEMP
				#screen.blit(image_list[3], (((tile_x*scaled_tile_size_x)-(camera_x*tile_scale_x))+(camera_screen_x*(scaled_tile_size_x*game_size_x)),(tile_y*scaled_tile_size_y)+((screen_size_y-game_size_y)*scaled_tile_size_y)))

	# Screen B (offsetted one screen length to the right)
	if not camera_screen_x == (level_size_x/game_size_x)-1:
		for tile_y in range(13):
			for tile_x in range(16):
				tile = image_list[level_data[tile_y][tile_x+(game_size_x*camera_screen_x)+game_size_x]]
				screen.blit(tile, (((tile_x*scaled_tile_size_x)-(camera_x*tile_scale_x))+(camera_screen_x*(scaled_tile_size_x*game_size_x))+(scaled_tile_size_x*game_size_x),(tile_y*scaled_tile_size_y)+((screen_size_y-game_size_y)*scaled_tile_size_y)))

	#Player Sprite
	screen.blit(image_list[-2],(((player_x-camera_x)*tile_scale_x),((player_y*(tile_scale_y)))))


	# Mouse placement thing
	if round((mouse_y-(scaled_tile_size_y/2))/scaled_tile_size_y)*scaled_tile_size_y > 48:
		screen.blit(image_list[selected_tile],((round((mouse_x-(scaled_tile_size_x/2))/scaled_tile_size_x)*scaled_tile_size_x)-((camera_x-(round(camera_x/tile_size_x)*tile_size_x))*tile_scale_x),round((mouse_y-(scaled_tile_size_y/2))/scaled_tile_size_y)*scaled_tile_size_y))
		screen.blit(image_list[-1],((round((mouse_x-(scaled_tile_size_x/2))/scaled_tile_size_x)*scaled_tile_size_x)-((camera_x-(round(camera_x/tile_size_x)*tile_size_x))*tile_scale_x),round((mouse_y-(scaled_tile_size_y/2))/scaled_tile_size_y)*scaled_tile_size_y))
		

	pygame.display.flip()
