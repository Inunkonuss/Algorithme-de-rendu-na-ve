import math
import time
    
epsilon = 1e-8  # Petite marge d'erreur

vertices = [
[-135,55,55],[-133,-18,-18],[1,-24,-24],[61,-92,-92],[118,-39,-39],[98,79,79],[19,62,62],[14,46,46],
[-73,86,20],[-76,-51,20],[29,-48,20],[20,63,20],[-22,117,20],
]

faces = [
   [*range(8)],
   [*range(8,13)],
]

meshes = [
    [*range(len(faces))],
]
debug = {
    "triangulation" : False,
    "face_intersect" : False,
    "sort_faces" : False,
}
triangulated_faces = []

def norm_of (vector):
    norm = math.sqrt(vector[0]**2+vector[1]**2+vector[2]**2)
    return norm

def vector_of(vertice_1, vertice_2):
    if type(vertice_1) == int:
        if vertice_1<len(vertices):
            vertice_1 = vertices[vertice_1]
        else:
            print(f"Err (vector_of) : Le point {vertice_1}, n'existe pas")
            
    if type(vertice_2) == int:
        if vertice_2<len(vertices):
            vertice_2 = vertices[vertice_2]
        else:
            print(f"Err (vector_of) : Le point {vertice_1}, n'existe pas")
    # print(f"{type(vertice_1)}")
    if type(vertice_1) == list and type(vertice_2) == list and len(vertice_1) == 3 and len(vertice_2) == 3:
        vector = [vertice_2[i]-vertice_1[i] for i in range(3)]
        return vector
    else:
        print(f"Err (vector_of) : Le(s) point(s) {vertice_1, vertice_2}, n'est/ne sont pas acceptée(s)")
        return None

def dot_product_of(vector_1, vector_2):
    # Input : list[int], list[int]
    # Output : int
    if type(vector_1)==list and type(vector_2)==list:
        if len(vector_1) == 3 and len(vector_2) == 3:
            # On a vraiment besoin d'un message d'erreur si le contenu de la liste n'est pas un int ?
            scalar = sum(vector_1[i] * vector_2[i] for i in range(3))
            return scalar
        else : 
            print(f"Err (dot_product_of) : La longueur de l'un ou des vecteurs {vector_1, vector_2}, n'est/ne sont pas acceptée(s)")
            return None
    else:
        print(f"Err (dot_product_of) : La forme de l'un ou des vecteurs {vector_1, vector_2}, n'est/ne sont pas acceptée(s)")
        return None

def cross_product_of (vector_1, vector_2):
    normal_vector = []
    normal_vector.append(vector_1[1]*vector_2[2]-vector_1[2]*vector_2[1])
    normal_vector.append(vector_1[2]*vector_2[0]-vector_1[0]*vector_2[2])
    normal_vector.append(vector_1[0]*vector_2[1]-vector_1[1]*vector_2[0])
    return normal_vector

def equation_of_the_plane_of (vector_1, vector_2, point):
    if type(point) == int :
        point = vertices[point]
    plane = cross_product_of(vector_1, vector_2)
    plane.append(-sum(plane[i] * point[i] for i in range(3)))
    return plane

def point_of_intersection(plane, vector, point):
    if type(point) == int:
        point = vertices[point]
    t = -(sum(plane[i]*point[i] for i in range(3))+plane[3])/sum(plane[i]*vector[i] for i in range(3))
    intersection = [point[i]+vector[i]*t for i in range(3)]
    return intersection

def normalize_vector(vector_1, vector_2):
    normal_vector = cross_product_of(vector_1, vector_2)
    norm_of_unit_vector = norm_of(normal_vector)
    if norm_of_unit_vector>epsilon:
        unit_vector = [normal_vector[i]/norm_of_unit_vector for i in range(3)]
    else:
        unit_vector = [0,0,0]
    return unit_vector

def bounding_box_of(triangle):
    x_coordinates = [triangle[i][0] for i in range(3)]
    y_coordinates = [triangle[i][1] for i in range(3)]
    z_coordinates = [triangle[i][2] for i in range(3)]
    return min(x_coordinates), max(x_coordinates), min(y_coordinates), max(y_coordinates), min(z_coordinates), max(z_coordinates)

def is_in_bounding_box(box_coordinnates, vertice):
    x_min, x_max, y_min, y_max, z_min, z_max = box_coordinnates
    return x_min <= vertice[0] <= x_max and y_min <= vertice[1] <= y_max and z_min <= vertice[2] <= z_max

def point_belong_to_face (face, point):
    vector_1 = vector_of(face[0], face[1])
    vector_2 = vector_of(face[0], face[2])
    triangle_area = norm_of(cross_product_of(vector_1, vector_2))/2

    subtriangle = []
    
    for i in range(3):
        vector_1 = vector_of(face[i-1], point)
        vector_2 = vector_of(face[i], point)
        subtriangle.append(norm_of(cross_product_of(vector_1, vector_2))/2)
    
    return triangle_area == sum(subtriangle)

def triangulation(vertices_list):
    # Input : list[int] (ex : [0,1,2,3] (points index))
    # Output : list[list[int]] (ex : [[0,1,2],[1,2,3]] (points index))
    triangulated_faces = [[],[]]
        
    vector_1 = vector_of(vertices_list[-1],vertices_list[0])
    vector_2 = vector_of(vertices_list[-1],vertices_list[-2])
    reference_unit_vector = normalize_vector(vector_1, vector_2)
    
    unit_vector_index = 1
    while norm_of(reference_unit_vector)==0 :
        vector_1 = vector_of(vertices_list[unit_vector_index-1],vertices_list[unit_vector_index])
        vector_2 = vector_of(vertices_list[unit_vector_index-1],vertices_list[unit_vector_index-2])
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

                        vector_1 = vector_of(vertices_list[j][i-1],vertices_list[j][i])
                        vector_2 = vector_of(vertices_list[j][i-1],vertices_list[j][i-2])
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
    return triangulated_faces[1 if len(vertices_list[0]) > len(vertices_list[1]) else 0]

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

def faces_intersect(face_1, face_2):
    # Input : list, list avec face_1 le plan, et la face_2, le triangle à tester
    # Elle renvoie les faces de devant et de derrière
    
    is_subdivided = False
    subdivided_faces = []
    back_vertices = []
    front_vertices = []
    center_vertices = []

    vector_1 = vector_of(face_1[0],face_1[2])
    vector_2 = vector_of(face_1[0],face_1[1])
    reference_unit_vector = normalize_vector(vector_1, vector_2)

    for k in range(3):
        vector_check = vector_of(face_1[0], face_2[k])
        relative_position = dot_product_of(reference_unit_vector, vector_check)
        if abs(relative_position)<epsilon:
            center_vertices.append(vertices[k])
        elif relative_position>0:
            front_vertices.append(k)
        else:
            back_vertices.append(k)

    if len(back_vertices) != 0 and len(front_vertices)!=0:
        is_subdivided = True
        plane = equation_of_the_plane_of(vector_1, vector_2, vertices[face_1[0]])
        for i in range(len(back_vertices)):
            for j in range(len(front_vertices)):
                intersection = point_of_intersection(plane, vector_of(face_2[back_vertices[i]], face_2[front_vertices[j]]), vertices[face_2[back_vertices[i]]])
                vertices.append(intersection)
                center_vertices.append(len(vertices)-1)
        for i in range(len(back_vertices)):
            subdivided_faces.append([face_2[back_vertices[:i+1][j]] for j in range(len(back_vertices[:i+1]))]+center_vertices[i:])
        for i in range(len(front_vertices)): 
            subdivided_faces.append([face_2[front_vertices[:i+1][j]] for j in range(len(front_vertices[:i+1]))]+center_vertices[i:])
    else:
        subdivided_faces.append(face_2)
    return subdivided_faces, is_subdivided

def divide_intersection(face_list):
    index = 0
    while index<= len(face_list):
        faces_to_remove = []
        for i in range(index+1, len(face_list)):
            subdivided_faces, is_subdivided = faces_intersect(face_list[index], face_list[i])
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
    vector_1 = vector_of(face_1[0],face_1[2])
    vector_2 = vector_of(face_1[0],face_1[1])
    reference_unit_vector = normalize_vector(vector_1, vector_2)
    if reference_unit_vector[2]<0:
        reference_unit_vector = [reference_unit_vector[i]*-1 for i in range(3)]

    for k in range(3):
        vector_check = vector_of(face_1[0], face_2[k])
        relative_position = dot_product_of(reference_unit_vector, vector_check)
        if abs(relative_position)>epsilon:
            z_index = 1 if relative_position>0 else -1
            break
            
        if debug["face_intersect"] :
            print(f"Relative position{relative_position}")
            print(f"Unit vector {reference_unit_vector}")
            print(f"Vector check {vector_check}")

    return z_index

def sort_faces(faces_list):
    sorted_faces = [faces_list[:]]
    group_to_check= [0]

    while len(group_to_check)>0:
        group_to_check.sort(reverse=True)
        sorted_faces.insert(group_to_check[0]+1, [])
        sorted_faces.insert(group_to_check[0], [])

        previous_group = group_to_check[0]
        current_group = group_to_check[0]+1
        next_group = group_to_check[0]+2
        for j in range(len(sorted_faces[current_group])-1):
            z_index = compare_faces(triangulated_faces[sorted_faces[current_group][0]],triangulated_faces[sorted_faces[current_group][j+1]])
            if debug["sort_faces"] :
                print(f"Z_index {z_index}")
            if z_index>0:#L'ordre est à l'envers pour dessiner du fond vers le devant
                sorted_faces[next_group].append(sorted_faces[current_group][j+1])
            else:
                sorted_faces[previous_group].append(sorted_faces[current_group][j+1])
        if debug["sort_faces"] :
            print(f"Current face : {current_group}")
            print(f"Face : {sorted_faces}")
        sorted_faces[current_group]=[sorted_faces[current_group][0]]
        group_to_check.pop(0)
        if debug["sort_faces"] :
            print(f"Les faces : {sorted_faces}")
            print(f"Les groupes : {group_to_check}")
            print(f"")
        if len(sorted_faces[next_group])==0:
            sorted_faces.pop(next_group)
        elif len(sorted_faces[next_group])>1:
            group_to_check.append(next_group)
        if len(sorted_faces[previous_group])==0:
            sorted_faces.pop(previous_group)
        elif len(sorted_faces[previous_group])>1:
            group_to_check.append(previous_group)
        if debug["sort_faces"] :
            print(f"Les faces bis : {sorted_faces}")
            print(f"Les groupes bis : {group_to_check}")
            print(f"")
    if debug["sort_faces"] :
        print(f"Les faces {sorted_faces}")
    sorted_faces = [face[0] for face in sorted_faces]
    return sorted_faces

# Start

start_time = time.time()  # Enregistrer l'heure de début

triangulated_faces = divide_intersection(triangulate_meshes(0))

faces_index=[*range(0,len(triangulated_faces))]

sorted_faces = sort_faces(faces_index)

test = True
if test:

    time_list = []

    for i in range(100):
        
        start_time = time.time()  # Enregistrer l'heure de début

        for j in range(500):
            result = sort_faces(faces_index)
            # print(f"{result}")
        end_time = time.time()  # Enregistrer l'heure de fin

        # Temps total d'exécution
        execution_time = end_time - start_time
        time_list.append(execution_time)

        # print(f"Le script a pris {execution_time:.5f} secondes.")



    print(f"Le script a pris en moyenne {sum(time_list)/len(time_list):.5f} secondes.")
else:
    for i in range(len(faces)):
        if i!=0:
            result = sort_faces(faces[0], faces[i])

            print(f"{result}")


    end_time = time.time()  # Enregistrer l'heure de fin

    # Temps total d'exécution
    execution_time = end_time - start_time
    print(f"Le script a pris {execution_time:.5f} secondes.")


