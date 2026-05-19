import math
import pygame
import numpy as np
import sys


pygame.init()
width = 800
height = 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Simulation 3d")
font = pygame.font.Font(None, 24)  # Police par défaut, taille 24
clock = pygame.time.Clock()

colors = {
    "black": (0,0,0),
    "red": (255, 0, 0),
}

vertices =np.array([

[0, 0, 95.10565162705488],[85.06508083740471, 0, 42.532540418702354],[26.28655560876784, 80.90169944, 42.532540418702354],[-68.8190960274702, 50.00000000193382, 42.532540418702354],[-68.8190960274702, -50.00000000193382, 42.532540418702354],[26.28655560876784, -80.90169944, 42.532540418702354],[68.8190960274702, 50.00000000193382, -42.53254041870237],[-26.28655560876784, 80.90169944, -42.53254041870237],[-85.06508083740471, 0, -42.53254041870237],[-26.28655560876784, -80.90169944, -42.53254041870237],[68.8190960274702, -50.00000000193382, -42.53254041870237],[0, 0, -95.10565162705488],

])

faces = [
[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5], [0, 5, 1], [1, 2, 6], [2, 3, 7], [3, 4, 8], [4, 5, 9], [5, 1, 10], [1, 10, 6], [2, 6, 7], [3, 7, 8], [4, 8, 9], [5, 9, 10], [11, 6, 7], [11, 7, 8], [11, 8, 9], [11, 9, 10], [11, 10, 6], 

]

meshes = [
    [*range(20)],
]

triangulated_faces = []
faces_color = []

# Souris
mouse_x_init = 0
mouse_y_init = 0
mouse_dx = 0
mouse_dy = 0
mouse_left_is_pressed = 0
mouse_middle_is_pressed = 0
mouse_right_is_pressed = 0
# Transformation
rotation_x = 0
rotation_y = 0
rotation_z = 0
v_rotation = 0
rotation_dir = 0
v_max = 100
frottement = 0.1

cam_x=width/2
cam_y=height/2
epsilon = 1e-8

def adjust_rotation(rotation, positive_key, negative_key, keys, v_max):
    if keys[positive_key]:
        if rotation < v_max:
            rotation += 1
    elif keys[negative_key]:
        if rotation > -v_max:
            rotation -= 1
    return rotation

def vertices_translation(point_index, translation_x, translation_y):
    global vertices
    x, y, z = vertices[point_index]
    x_transform = x + translation_x
    y_transform = y + translation_y
    vertices[point_index]=[x_transform,y_transform,z]
    
def vertices_rotation(point_index, rotation_x, rotation_y, rotation_z):
    x, y, z = vertices[point_index]
    y_transform = y*math.cos(rotation_x) - z*math.sin(rotation_x)
    z_transform = y*math.sin(rotation_x) + z*math.cos(rotation_x)
    y = y_transform
    z = z_transform
    x_transform = x*math.cos(rotation_y) - z*math.sin(rotation_y)
    z_transform = x*math.sin(rotation_y) + z*math.cos(rotation_y)
    x = x_transform
    z = z_transform
    x_transform = x*math.cos(rotation_z) - y*math.sin(rotation_z)
    y_transform = x*math.sin(rotation_z) + y*math.cos(rotation_z)

    return [x_transform,y_transform,z_transform]

def normalize_vector(vector_1, vector_2):
    n = np.cross(vector_1, vector_2)
    norm = np.linalg.norm(n)
    return n / norm if norm > epsilon else np.zeros(3)

def compare_faces(face_1, face_2):
    # Input : list, list avec face_1 le plan, et la face_2, le triangle à tester
    # Elle renvoie les faces de devant et de derrière

    z_index = -1    
    vector_1 = np.array(vertices[face_1[0]])-np.array(vertices[face_1[2]])
    vector_2 = np.array(vertices[face_1[0]])-np.array(vertices[face_1[1]])
    reference_unit_vector = normalize_vector(vector_1, vector_2)
    if reference_unit_vector[2]<0:
        reference_unit_vector = [reference_unit_vector[i]*-1 for i in range(3)]

    for k in range(3):
        vector_check = np.array(vertices[face_1[0]])-np.array(vertices[face_2[k]])
        relative_position = np.dot(reference_unit_vector, vector_check)
        if abs(relative_position)>epsilon:
            z_index = 1 if relative_position>0 else -1
            break

    return z_index

def sort_faces(faces_list):
    # print(f"{faces_list}")
    sorted_faces = [faces_list[0]]
    sorted_faces.insert(1, [])
    sorted_faces.insert(0, [])
    for i in range(len(faces_list)-1):
        z_index = compare_faces(triangulated_faces[faces_list[0]], triangulated_faces[faces_list[i+1]])
        if z_index<0:
            sorted_faces[0].append(faces_list[i+1])
        else:
            sorted_faces[2].append(faces_list[i+1])
    if len(sorted_faces[2])==0:
        sorted_faces.pop(2)
    elif len(sorted_faces[2])==1:
        sorted_faces[2:3] = sorted_faces[2]
    else:
        sorted_faces[2:3] = sort_faces(sorted_faces[2])
    
    if len(sorted_faces[0])==0:
        sorted_faces.pop(0)
    elif len(sorted_faces[0])==1:
        sorted_faces[0:1] = sorted_faces[0]
    else:
        sorted_faces[0:1] = sort_faces(sorted_faces[0])
    return sorted_faces

def draw_faces(vertices_list, color):
    # Input : list[int], tuple (ex : [0,1,2,3],(255,255,255))
    # Output : bool (ex : True)
    sommets =[]
    for i in range(len(vertices_list)):
        sommets.append((vertices[vertices_list[i]][0]+cam_x,vertices[vertices_list[i]][1]+cam_y))
    pygame.draw.polygon(screen, color, sommets)

def draw_mesh(mesh_index):
    # Input : int (ex : 0)
    # Output : null
    if mesh_index<len(meshes):
        triangulated_mesh_index=[*range(0, len(triangulated_faces))]
        sorted_list = sort_faces(triangulated_mesh_index)
        # sorted_list = [18, 70, 19, 39, 71]
        for i in range(len(sorted_list)):
            if draw_faces(triangulated_faces[sorted_list[i]], faces_color[sorted_list[i]]):
                print(f"Err (draw_mesh) : Une erreur est apparue à la face {sorted_list[i]}")
    else:
        print(f"Err (draw_mesh) : La figure {mesh_index}, n'existe pas")

def triangulate_meshes(mesh):
    # Input : int (ex : 0 (mesh index))
    # Output : list[list[int]], (ex : [[0,1,2],[2,3,4]] (vertices index))
    for i in range(len(meshes[mesh])):
        triangulated_faces.extend([faces[meshes[mesh][i]]])
    return triangulated_faces

triangulated_faces = triangulate_meshes(0)
faces_index=[*range(0,len(triangulated_faces))]

running = True
while running:
    clock.tick(120)
    # delta_time = clock.tick(120)  # Temps depuis la dernière frame (en ms)

    translation_x = 0
    translation_y = 0

    keys = pygame.key.get_pressed()
    if v_rotation > 0:
        v_rotation-= frottement
    else:
        v_rotation = 0
        alpha = math.pi/2
        beta = math.pi/2
    
    rotation_y = adjust_rotation(rotation_y, pygame.K_RIGHT,pygame.K_LEFT , keys, v_max)
    rotation_x = adjust_rotation(rotation_x,pygame.K_DOWN ,pygame.K_UP , keys, v_max)
    rotation_z = adjust_rotation(rotation_z,pygame.K_PAGEDOWN ,pygame.K_PAGEUP , keys, v_max)

    v_rotation = np.linalg.norm(np.array([rotation_x, rotation_y, rotation_z]))
    print(f"rotation : {rotation_x} {rotation_y} {rotation_z}")
    print(f"v_rotation : {v_rotation}")
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT or event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
    
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_x_init=event.pos[0]
                mouse_y_init=event.pos[1]
                mouse_left_is_pressed=1
            elif event.button == 2:
                mouse_x_init=event.pos[0]
                mouse_y_init=event.pos[1]
                mouse_middle_is_pressed=1
            elif event.button == 3:
                mouse_x_init=event.pos[0]
                mouse_y_init=event.pos[1]
                mouse_right_is_pressed=1

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                mouse_left_is_pressed=0
            elif event.button == 2:
                mouse_middle_is_pressed=0
            elif event.button == 3:
                mouse_right_is_pressed=0 

        if event.type == pygame.MOUSEMOTION:
            pos = pygame.mouse.get_pos()
            if mouse_left_is_pressed or mouse_middle_is_pressed or mouse_right_is_pressed:
                mouse_dx=pos[0]-mouse_x_init
                mouse_dy=pos[1]-mouse_y_init
                mouse_x_init=pos[0]
                mouse_y_init=pos[1]
                if mouse_left_is_pressed:
                    rotation_x=mouse_dy*3
                    rotation_y=mouse_dx*3
                if mouse_right_is_pressed:
                    rotation_z=mouse_dy*3
                if mouse_middle_is_pressed:
                    cam_x += mouse_dx
                    cam_y += mouse_dy

    screen.fill(colors["black"])

    for i in range(len(vertices)):
        vertices[i]=vertices_rotation(i, rotation_x/100,rotation_y/100,rotation_z/100)
        vertices_translation(i, translation_x,translation_y)

    
    color_list = [(name, value) for name, value in colors.items() if name not in ["black", "white"]]
    sorted_faces = sort_faces(faces_index)
    for i in range(len(sorted_faces)):

        angle =  normalize_vector(np.array(vertices[triangulated_faces[sorted_faces[i]][0]])-np.array(vertices[triangulated_faces[sorted_faces[i]][1]]),np.array(vertices[triangulated_faces[sorted_faces[i]][0]])-np.array(vertices[triangulated_faces[sorted_faces[i]][2]]))
        draw_faces(triangulated_faces[sorted_faces[i]], (abs(angle[1]*200)+55,0,0))
    # texte = font.render(f"{delta_time} ms/frame", True, (255, 255, 255))
    # screen.blit(texte, (10, 10))  # Affichage en haut à gauche
    pygame.display.flip()
pygame.quit()
sys.exit()