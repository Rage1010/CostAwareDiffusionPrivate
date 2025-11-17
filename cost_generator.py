import numpy as np

arr = np.random.uniform(0, 5, size=(200, 200))

np.save("data/toydata/cost.npy", arr)