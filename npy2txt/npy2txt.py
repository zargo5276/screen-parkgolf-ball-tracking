import numpy as np

camera_matrix = np.load('camera_matrix.npy')
dist_coeffs = np.load('dist_coeffs.npy')

np.savetxt('camera_matrix.txt', camera_matrix, fmt='%.8f')
np.savetxt('dist_coeffs.txt', dist_coeffs, fmt='%.8f')
