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
    "white": (255, 255, 255),
    "black": (0,0,0),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "magenta": (255, 0, 255),
    "cyan": (0, 255, 255),
    "yellow": (255, 255, 0)
}

vertices = [
    # Cube
    [-50,-50,-50],#0
    [-50,50,-50],#1
    [-50,-50,50],#2
    [-50,50,50],#3
    [50,-50,-50],#4
    [50,50,-50],#5
    [50,-50,50],#6
    [50,50,50],#7

[0, 0, 0],[85.06508083740471, 0, -52.57311120835253],[26.28655560876784, 80.90169944, -52.57311120835253],[-68.8190960274702, 50.00000000193382, -52.57311120835253],[-68.8190960274702, -50.00000000193382, -52.57311120835253],[26.28655560876784, -80.90169944, -52.57311120835253],[68.8190960274702, 50.00000000193382, -137.63819204575725],[-26.28655560876784, 80.90169944, -137.63819204575725],[-85.06508083740471, 0, -137.63819204575725],[-26.28655560876784, -80.90169944, -137.63819204575725],[68.8190960274702, -50.00000000193382, -137.63819204575725],[0, 0, -190.21130325410977],
]

faces = [
    # Cube
    [0,1,3,2],
    [0,2,6,4],
    [1,3,7,5],
    [1,0,4,5],
    [3,2,6,7],
    [4,5,7,6],

[8, 9, 10], [8, 10, 11], [8, 11, 12], [8, 12, 13], [8, 13, 9], [9, 10, 14], [10, 11, 15], [11, 12, 16], [12, 13, 17], [13, 9, 18], [9, 13, 14], [10, 14, 15], [11, 15, 16], [12, 16, 17], [13, 9, 18], 
]
color_index = [
    colors["red"],
    colors["blue"],
    colors["magenta"],
    colors["cyan"],
    colors["yellow"],
    colors["green"],
]

meshes = [
    [0,1,2,3,4,5],

    [*range(6,21)]
]

triangulated_faces = []
faces_color = []

debug = {
    "triangulation":False,
    "face_intersect":False,
    "sort_faces" : False
}

# Souris
mouse_x_init = 0
mouse_y_init = 0
mouse_dx = 0
mouse_dy = 0
mouse_left_is_pressed = 0
mouse_middle_is_pressed = 0
mouse_right_is_pressed = 0
mesh_scale = 1
# Transformation
rotation_x = 0
rotation_y = 0
rotation_z = 0
v_max = 100000

translation_x=0
translation_y=0

cam_x=width/2
cam_y=height/2
epsilon = 1e-8  # Petite marge d'erreur

def adjust_rotation(rotation, positive_key, negative_key, keys, v_max):
    if keys[positive_key]:
        if rotation < v_max:
            rotation += 1
    elif keys[negative_key]:
        if rotation > -v_max:
            rotation -= 1
    else:
        if rotation > 0:
            rotation -= 1
        elif rotation < 0:
            rotation += 1
    return rotation

# Math functions 

# Vertices manipualtions

def vertices_translation(point_index, translation_x, translation_y):
    global vertices
    x, y, z = vertices[point_index]
    x_transform = x + translation_x
    y_transform = y + translation_y
    vertices[point_index]=[x_transform,y_transform,z]
    
def vertices_rotation(point_index, rotation_x, rotation_y, rotation_z):
    global vertices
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
    vertices[point_index]=[x_transform,y_transform,z_transform]

# Geometry check

def cross_product_of (vector_1, vector_2):
    # Input : list[int], list[int]
    # Output : list[int]
    return np.cross(np.array(vector_1), np.array(vector_2))

def equation_of_the_plane_of (vector_1, vector_2, point):
    if type(point) == int :
        point = vertices[point]
    plane = cross_product_of(vector_1, vector_2)
    plane.append(-sum(plane[i] * point[i] for i in range(3)))
    return plane

def point_of_intersection(plane, vector, point):
    plane = np.array(plane)
    direction = np.array(direction)
    point = np.array(point)
    
    denom = np.dot(plane[:3], direction)
    if denom == 0:
        print("La droite est parallèle au plan (pas d'intersection ou une infinité)")
        return None
    t = -(np.dot(plane[:3], point) + plane[3]) / denom
    intersection = point + t * direction
    return intersection

def normalize_vector(vector_1, vector_2):
    n = np.cross(vector_1, vector_2)
    norm = np.linalg.norm(n)
    return n / norm if norm > epsilon else np.zeros(3)

def bounding_box_of(triangle):
    x_coordinates = [triangle[i][0] for i in range(3)]
    y_coordinates = [triangle[i][1] for i in range(3)]
    z_coordinates = [triangle[i][2] for i in range(3)]
    return min(x_coordinates), max(x_coordinates), min(y_coordinates), max(y_coordinates), min(z_coordinates), max(z_coordinates)

def is_in_bounding_box(box_coordinnates, vertice):
    x_min, x_max, y_min, y_max, z_min, z_max = box_coordinnates
    return x_min <= vertice[0] <= x_max and y_min <= vertice[1] <= y_max and z_min <= vertice[2] <= z_max

def point_belong_to_face (face, point):
    vector_1 = np.array(face[0])-np.array(face[1])
    vector_2 = np.array(face[0])-np.array(face[2])
    triangle_area = np.linalg.norm(cross_product_of(vector_1, vector_2))/2

    subtriangle = []
    
    for i in range(3):
        vector_1 = np.array(face[i-1])-np.array(point)
        vector_2 = np.array(face[i])-np.array(point)
        subtriangle.append(np.linalg.norm(cross_product_of(vector_1, vector_2))/2)
    
    return triangle_area == sum(subtriangle)

def triangulation(vertices_list):
    # Input : list[int] (ex : [0,1,2,3] (points index))
    # Output : list[list[int]] (ex : [[0,1,2],[1,2,3]] (points index))
    triangulated_faces = [[],[]]
    vector_1 = np.array(vertices[vertices_list[-1]])-np.array(vertices[vertices_list[0]])
    vector_2 = np.array(vertices[vertices_list[-1]])-np.array(vertices[vertices_list[-2]])
    reference_unit_vector = normalize_vector(vector_1, vector_2)
    
    unit_vector_index = 1
    while np.linalg.norm(reference_unit_vector)==0 :
        vector_1 = np.array(vertices_list[unit_vector_index-1])-np.array(vertices_list[unit_vector_index])
        vector_2 = np.array(vertices_list[unit_vector_index-1])-np.array(vertices_list[unit_vector_index-2])
        reference_unit_vector = normalize_vector(vector_1, vector_2)
        unit_vector_index+=1

    vertices_list = [vertices_list[:],vertices_list[:]]
    
    if debug["triangulation"]:
        print(f"Le vecteur unitaire de référence est : {reference_unit_vector}")
    
    while(len(vertices_list[0])>2 and len(vertices_list[1])>2):
        can_triangulate = [True, True]
        skip_iteration = [False, False]
        vertices_to_remove = [[],[]]
        
        if debug["triangulation"]:
            print(f"La liste des vertices : {vertices_list}")

        for i in range(max(len(vertices_list[0]),len(vertices_list[1]))):
            enough_length = len(vertices_list[0])-len(vertices_to_remove[0])<3 or len(vertices_list[1])-len(vertices_to_remove[1])<3
            if enough_length:
                break
            for j in range(2):
                if debug["triangulation"]:
                    print(f"")
                    print(f"{j}")
                    print(f"")
                if not skip_iteration[j]:
                    if can_triangulate[j] and i<len(vertices_list[j]):
                        is_last_vertex_invalid = -1 in vertices_to_remove[j] and i == len(vertices_list[j]) - 1
                        enough_length = len(vertices_list[0])-len(vertices_to_remove[0])<3 or len(vertices_list[1])-len(vertices_to_remove[1])<3

                        if debug["triangulation"]:
                            print(f"valide {len(vertices_list[0])-len(vertices_to_remove[0])<3 or len(vertices_list[1])-len(vertices_to_remove[1])<3}")
                            print(f"On vérifie les points {vertices_list[j][i], vertices_list[j][i-1],vertices_list[j][i-2]}")
                            print(f"Valide ? {is_last_vertex_invalid}, le point est {i}")
                        if is_last_vertex_invalid or enough_length:
                            break
                        vector_1 = np.array(vertices[vertices_list[j][i-1]])-np.array(vertices[vertices_list[j][i]])
                        vector_2 = np.array(vertices[vertices_list[j][i-1]])-np.array(vertices[vertices_list[j][i-2]])
                        unit_vector = normalize_vector(vector_1, vector_2)
                        if j==1:
                            unit_vector = [-x for x in unit_vector]
                        if debug["triangulation"]:
                            print(f"Les vecteurs sont : {vector_1, vector_2}")
                            print(f"Le vecteur unitaire est : {unit_vector}")

                        if all(math.isclose(unit_vector[i], reference_unit_vector[i], rel_tol=1e-9) for i in range(3)):#Syntaxe que je ne comprends absolument pas mais comme c'est chatgpt qui le dit, c'est bon alors
                            point_belongs_to_triangle = False
                            
                            bounding_box = bounding_box_of([vertices[vertices_list[j][i-2]], vertices[vertices_list[j][i-1]],vertices[vertices_list[j][i]]])
                            for k in range(len(vertices_list[j])):
                                if k not in {i, i-1, i-2} and k<i+len(vertices_list[j])-2 and is_in_bounding_box(bounding_box, vertices[vertices_list[j][k]]):

                                    point_belongs_to_triangle = point_belong_to_face([vertices_list[j][i-2],vertices_list[j][i-1],vertices_list[j][i]], vertices[vertices_list[j][k]])
                                    if debug["triangulation"]:
                                        print(f"La liste est : {vertices_list[j]} et la position est : {k} alors le point est {vertices_list[j][k]}")
                                        print(f"Le point dans le triangle ? {point_belongs_to_triangle} au point {vertices_list[j][k]}")
                                    if point_belongs_to_triangle:
                                        break # Break pour la boucle for avec k pour vérifier si un point appartient au triangle
                            if not point_belongs_to_triangle:
                                skip_iteration[j] = True
                                vertices_to_remove[j].append(i-1)
                                if debug["triangulation"]:
                                    print(f"Les points à enlever : {vertices_to_remove[j]}")
                                triangulated_faces[j].append([vertices_list[j][i-2], vertices_list[j][i-1], vertices_list[j][i]])
                else:
                    skip_iteration[j] = False
                    if debug["triangulation"]:
                        print(f"On saute une itération dans {j}")
                        print(f" ")

        for i in range(2):
            if vertices_to_remove[i] == []:
                can_triangulate[i] = False
            else:
                for j in sorted(vertices_to_remove[i], reverse=True):
                    vertices_list[i].pop(j)
                    if debug["triangulation"]:
                        print(f"Les points restants : {vertices_list[i]}, en enlevant {vertices_to_remove[i]}")
        if not can_triangulate[0] and not can_triangulate[1]:
            print("Erreur dans la triangulation : problème détecté dans la figure")
            break
        if debug["triangulation"]:
            print(f"Les listes de vertices sont : {vertices_list[0],vertices_list[1]}")
            print(f"Les triangles sont : {triangulated_faces[0], triangulated_faces[1]}")
    return triangulated_faces[1 if len(vertices_list[0]) > len(vertices_list[1]) else 0]

def faces_intersect(face_1, face_2):
    # Input : list, list avec face_1 le plan, et la face_2, le triangle à tester
    # Elle renvoie les faces de devant et de derrière

    subdivided_faces = []
    back_vertices = []
    front_vertices = []
    center_vertices = []
    vector_1 = np.array(face_1[0])-np.array(face_1[2])
    vector_2 = np.array(face_1[0])-np.array(face_1[1])
    reference_unit_vector = normalize_vector(vector_1, vector_2)

    for k in range(3):
        vector_check = np.array(face_1[0])- np.array(face_2[k])
        relative_position = np.dot(reference_unit_vector, vector_check)
        if abs(relative_position)<epsilon:
            center_vertices.append(vertices[k])
        elif relative_position>0:
            front_vertices.append(k)
        else:
            back_vertices.append(k)

    if len(back_vertices) != 0 and len(front_vertices)!=0:
        plane = equation_of_the_plane_of(vector_1, vector_2, vertices[face_1[0]])
        for i in range(len(back_vertices)):
            for j in range(len(front_vertices)):
                intersection = point_of_intersection(plane, np.array(face_2[back_vertices[i]])-np.array(face_2[front_vertices[j]]), vertices[face_2[back_vertices[i]]])
                vertices.append(intersection)
                center_vertices.append(len(vertices)-1)
        for i in range(len(back_vertices)):
            subdivided_faces.append([face_2[back_vertices[:i+1][j]] for j in range(len(back_vertices[:i+1]))]+center_vertices[i:])
        for i in range(len(front_vertices)): 
            subdivided_faces.append([face_2[front_vertices[:i+1][j]] for j in range(len(front_vertices[:i+1]))]+center_vertices[i:])
    else:
        subdivided_faces.append(face_2)
    print(f"Faces {subdivided_faces}")
    return subdivided_faces

def divide_intersection(face_list):
    print(f"Liste des faces {face_list}")
    index = 0
    while index<= len(face_list):
        faces_to_remove = []
        for i in range(index+1, len(face_list)):
            subdivided_faces = faces_intersect(face_list[index], face_list[i])
            print(f"{subdivided_faces}")
            faces_to_remove.append(i)
            face_list.extend(subdivided_faces)
        for i in sorted(faces_to_remove, reverse=True):
            face_list.pop(i)
        index+=1
    return face_list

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
            
        if debug["face_intersect"] :
            print(f"Relative position{relative_position}")
            print(f"Unit vector {reference_unit_vector}")
            print(f"Vector check {vector_check}")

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
    f = 100
    for i in range(len(vertices_list)):
        x = vertices[vertices_list[i]][0]
        y = vertices[vertices_list[i]][1]
        z = vertices[vertices_list[i]][2]+500
        if vertices_list[i]<len(vertices):
            sommets.append(((x*mesh_scale+cam_x)/z*f,(y*mesh_scale+cam_y)/z*f))
            error=False
        else:
            print(f"Err (draw_faces) : Le sommet {vertices_list[i]} n'existe pas")
            error=True
    pygame.draw.polygon(screen, color, sommets)
    return error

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
    # Output : list[list[int]], list[tuple] (ex : [[0,1,2],[2,3,4]], [(255,0,0)] (vertices index))
    if mesh<len(meshes):
        for i in range(len(meshes[mesh])):
            result = triangulation(faces[meshes[mesh][i]])
            triangulated_faces.extend(result)
    else:
        print(f"Err (triangulate_mesh) : La figure {mesh}, n'existe pas")
    return triangulated_faces

# triangulated_faces = divide_intersection(triangulate_meshes(1))
triangulated_faces = triangulate_meshes(1)
faces_index=[*range(0,len(triangulated_faces))]
# running = False
running = True
while running:
    clock.tick(120)
    delta_time = clock.tick(120)  # Temps depuis la dernière frame (en ms)


    translation_x = 0
    translation_y = 0

    keys = pygame.key.get_pressed()

    rotation_y = adjust_rotation(rotation_y, pygame.K_LEFT, pygame.K_RIGHT, keys, v_max)
    rotation_x = adjust_rotation(rotation_x, pygame.K_UP, pygame.K_DOWN, keys, v_max)
    rotation_z = adjust_rotation(rotation_z, pygame.K_PAGEUP, pygame.K_PAGEDOWN, keys, v_max)
    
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

        if event.type == pygame.MOUSEWHEEL:
            if event.y > 0:
                mesh_scale +=0.1
            elif event.y < 0:
                mesh_scale -=0.1

    screen.fill(colors["black"])



    for i in range(len(vertices)):
        vertices_rotation(i, rotation_x/100,rotation_y/100,rotation_z/100)
        vertices_translation(i, translation_x,translation_y)

    
    color_list = [(name, value) for name, value in colors.items() if name not in ["black", "white"]]
    sorted_faces = sort_faces(faces_index)
    for i in range(len(sorted_faces)):

        angle =  normalize_vector(np.array(vertices[triangulated_faces[sorted_faces[i]][0]])-np.array(vertices[triangulated_faces[sorted_faces[i]][1]]),np.array(vertices[triangulated_faces[sorted_faces[i]][0]])-np.array(vertices[triangulated_faces[sorted_faces[i]][2]]))
        draw_faces(triangulated_faces[sorted_faces[i]], (abs(angle[1]*200)+55,0,0))
    texte = font.render(f"{delta_time} ms/frame", True, (255, 255, 255))
    screen.blit(texte, (10, 10))  # Affichage en haut à gauche
    pygame.display.flip()
pygame.quit()
sys.exit()