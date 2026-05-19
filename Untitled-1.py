from math import *
import sys

sys.set_int_max_str_digits(100000000) 
a=5**10000
print(a)
print(floor(log(a)/log(10))+1)