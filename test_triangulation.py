import math
import time

debug = {
    "triangulation" : False
}

vertices =[
    [-175,0,40],[-161,0,112],[-151,0,116],[-138,0,120],[-126,0,117],[-113,0,107],[-105,0,92],[-101,0,81],[-101,0,70],[-102,0,59],[-107,0,50],[-113,0,38],[-120,0,28],[-137,0,17],[-152,0,18],[-149,0,8],[-139,0,1],[-129,0,-1],[-115,0,-6],[-104,0,-5],[-93,0,-1],[-82,0,6],[-72,0,18],[-66,0,33],[-62,0,44],[-60,0,57],[-51,0,85],[-42,0,111],[-37,0,121],[-26,0,127],[-12,0,127],[-2,0,121],[8,0,114],[13,0,105],[15,0,88],[17,0,76],[16,0,58],[13,0,48],[7,0,38],[-3,0,33],[-15,0,30],[-30,0,25],[-42,0,21],[-53,0,20],[-61,0,9],[-63,0,-4],[-61,0,-21],[-59,0,-34],[-58,0,-48],[-57,0,-75],[-56,0,-85],[-55,0,-99],[-55,0,-113],[-55,0,-124],[-55,0,-135],[-59,0,-145],[-69,0,-152],[-84,0,-157],[-95,0,-159],[-108,0,-156],[-118,0,-149],[-123,0,-140],[-126,0,-127],[-127,0,-102],[-127,0,-91],[-126,0,-80],[-124,0,-63],[-124,0,-52],[-123,0,-41],[-124,0,-31],[-126,0,-21],[-139,0,-10],[-149,0,-1],[-162,0,11],[-172,0,18],[-178,0,28],[-181,0,38],
]

faces=[
    [*range(len(vertices))]
]

def cross_product_of (vector_1, vector_2):
    normal_vector = []
    normal_vector.append(vector_1[1]*vector_2[2]-vector_1[2]*vector_2[1])
    normal_vector.append(vector_1[2]*vector_2[0]-vector_1[0]*vector_2[2])
    normal_vector.append(vector_1[0]*vector_2[1]-vector_1[1]*vector_2[0])
    return normal_vector
def norm_of (vector):
    return math.sqrt(vector[0]**2+vector[1]**2+vector[2]**2)
def vector_of(vertice_1, vertice_2):
    if isinstance(vertice_1, int):
        if vertice_1<len(vertices) and vertice_1 >= 0:
            vertice_1 = vertices[vertice_1]
        else:
            print(f"Err (vector_of) : Le point {vertice_1}, n'existe pas")
            
    if isinstance(vertice_2, int):
        if vertice_2<len(vertices) and vertice_2 >= 0:
            vertice_2 = vertices[vertice_2]
        else:
            print(f"Err (vector_of) : Le point {vertice_2}, n'existe pas")

    if isinstance(vertice_1, list) and isinstance(vertice_2, list) and len(vertice_1) == 3 and len(vertice_2) == 3:
        vector = [vertice_2[i]-vertice_1[i] for i in range(3)]
        return vector
    else:
        print(f"Err (vector_of) : Le(s) point(s) {vertice_1, vertice_2}, n'est/ne sont pas acceptée(s)")
        return None
def normalize_vector(vector_1, vector_2):
    normal_vector = cross_product_of(vector_1, vector_2)
    epsilon = 1e-8  # Petite marge d'erreur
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
                                        break # Break pour la boucle for avec j pour vérifier si un point appartient au triangle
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

test = False
if test:

    time_list = []

    for i in range(100):
        
        start_time = time.time()  # Enregistrer l'heure de début

        for j in range(100000):
            result = triangulation(faces[0][:])
            # print(f"{result}")
        end_time = time.time()  # Enregistrer l'heure de fin

        # Temps total d'exécution
        execution_time = end_time - start_time
        time_list.append(execution_time)

        print(f"Le script a pris {execution_time:.5f} secondes.")



    print(f"Le script a pris en moyenne {sum(time_list)/len(time_list):.5f} secondes.")
else:
    result = triangulation(faces[0][:])
    print(f"{result}")

    # # # Alt + z pour enlever le retour automatique à la ligne