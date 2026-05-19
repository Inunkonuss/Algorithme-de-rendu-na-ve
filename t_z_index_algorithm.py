import math
import time

vertices = [[-50, -50, 0], [50, -50, 0], [50, -150, 0], [-50, 0, 50], [-50, 0, -50], [50, 0, -50], [-50.0, 0.0, 0.0], [0.0, 0.0, 0.0]]

faces = [[1, 2, 0], [4, 6, 7], [4, 5, 7], [3, 6, 7]]

meshes = [
    [*range(len(faces))],
]

debug = {
    "triangulation" : False,
    "face_intersect" : False
}
triangulated_faces = []

epsilon = 1e-8  # Petite marge d'erreur


def vector_of (vertice_1, vertice_2):
    if type(vertice_1) == int:
        if vertice_1<len(vertices):
            vertice_1 = vertices[vertice_1]
        else:
            print(f"Err (dot_product_of) : Le point {vertice_1}, n'existe pas")
            
    if type(vertice_2) == int:
        if vertice_2<len(vertices):
            vertice_2 = vertices[vertice_2]
        else:
            print(f"Err (dot_product_of) : Le point {vertice_1}, n'existe pas")
    if type(vertice_1) == list and type(vertice_2) == list and len(vertice_1) == 3 and len(vertice_2) == 3:
        vector = [vertice_2[i]-vertice_1[i] for i in range(3)]
        return vector
    else:
        print(f"Err (dot_product_of) : Le(s) point(s) {vertice_1, vertice_2}, n'est/ne sont pas acceptée(s)")
        return None
def norm_of (vector):
    return math.sqrt(vector[0]**2+vector[1]**2+vector[2]**2)
def cross_product_of (vector_1, vector_2):
    normal_vector = []
    normal_vector.append(vector_1[1]*vector_2[2]-vector_1[2]*vector_2[1])
    normal_vector.append(vector_1[2]*vector_2[0]-vector_1[0]*vector_2[2])
    normal_vector.append(vector_1[0]*vector_2[1]-vector_1[1]*vector_2[0])
    return normal_vector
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
def normalize_vector(vector_1, vector_2):
    normal_vector = cross_product_of(vector_1, vector_2)
    norm_of_unit_vector = norm_of(normal_vector)
    if norm_of_unit_vector>epsilon:
        unit_vector = [normal_vector[i]/norm_of_unit_vector for i in range(3)]
    else:
        unit_vector = [0,0,0]
    return unit_vector
def equation_of_the_plane_of (vector_1, vector_2, point):
    plane = cross_product_of(vector_1, vector_2)
    plane.append(-sum(plane[i] * point[i] for i in range(3)))
    return plane
def point_of_intersection(plane, vector, point):
    t = -(sum(plane[i]*point[i] for i in range(3))+plane[3])/sum(plane[i]*vector[i] for i in range(3))
    intersection = [point[i]+vector[i]*t for i in range(3)]
    return intersection

def sort_faces(face_1, face_2):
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
start_time = time.time()  # Enregistrer l'heure de début


test = True
if test:

    time_list = []

    for i in range(100):
        
        start_time = time.time()  # Enregistrer l'heure de début

        for j in range(200):
            for k in range(len(faces)):
                if k!=0:
                    result = sort_faces(faces[0], faces[k])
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
