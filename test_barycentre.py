import pygame
import math
import sys

pygame.init()
width = 800
height = 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Test barycentre")

points=[
    [5,0,0],
    [0,0,0],
    [0,5,0],
    [3,1,0],
]



def cross_product_of(vector_1, vector_2):
    normal_vector = []
    normal_vector.append(vector_1[1]*vector_2[2]-vector_1[2]*vector_2[1])
    normal_vector.append(vector_1[2]*vector_2[0]-vector_1[0]*vector_2[2])
    normal_vector.append(vector_1[0]*vector_2[1]-vector_1[1]*vector_2[0])
    return normal_vector

def norm_of (vector):
    norm = math.sqrt(vector[0]**2+vector[1]**2+vector[2]**2)
    return norm

pygame.draw.line(screen, (255,0,0),(points[0][0]*50+width/2,points[0][1]*50+height/2),(points[1][0]*50+width/2,points[1][1]*50+height/2))
pygame.draw.line(screen, (255,0,0),(points[2][0]*50+width/2,points[2][1]*50+height/2),(points[1][0]*50+width/2,points[1][1]*50+height/2))
pygame.draw.line(screen, (255,0,0),(points[2][0]*50+width/2,points[2][1]*50+height/2),(points[0][0]*50+width/2,points[0][1]*50+height/2))
pygame.draw.line(screen, (255,0,0),(points[0][0]*50+width/2,points[0][1]*50+height/2),(points[3][0]*50+width/2,points[3][1]*50+height/2))
pygame.draw.line(screen, (255,0,0),(points[1][0]*50+width/2,points[1][1]*50+height/2),(points[3][0]*50+width/2,points[3][1]*50+height/2))
pygame.draw.line(screen, (255,0,0),(points[2][0]*50+width/2,points[2][1]*50+height/2),(points[3][0]*50+width/2,points[3][1]*50+height/2))
pygame.draw.circle(screen, (255,0,0), (points[3][0]*50+width/2,points[3][1]*50+height/2), 2)

vector_1=[
    points[0][0]-points[1][0],
    points[0][1]-points[1][1],
    points[0][2]-points[1][2],
]
vector_2=[
    points[2][0]-points[1][0],
    points[2][1]-points[1][1],
    points[2][2]-points[1][2],
]

triangle_area = norm_of(cross_product_of(vector_1, vector_2))/2
print(f"L'aire du triangle est {triangle_area}")

subtriangle_area=[]

vector_1 = [
    points[3][0]-points[0][0],
    points[3][1]-points[0][1],
    points[3][2]-points[0][2],
]
vector_2 = [
    points[3][0]-points[1][0],
    points[3][1]-points[1][1],
    points[3][2]-points[1][2],
]
subtriangle_area.append(norm_of(cross_product_of(vector_1, vector_2))/2)

vector_2 = [
    points[3][0]-points[2][0],
    points[3][1]-points[2][1],
    points[3][2]-points[2][2],
]
subtriangle_area.append(norm_of(cross_product_of(vector_1, vector_2))/2)

vector_1 = [
    points[3][0]-points[1][0],
    points[3][1]-points[1][1],
    points[3][2]-points[1][2],
]
subtriangle_area.append(norm_of(cross_product_of(vector_1, vector_2))/2)

print(f"Les aires des sous triangles sont {subtriangle_area}")
print(f"Le point dans le triangle ? {sum(subtriangle_area)==triangle_area}")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    pygame.display.flip()
pygame.quit()
sys.exit()