import pprint
b = [[0, 0, 0], [0], [0, 0]]
a = []

for i in range(len(b)):
    a.append([])
    for j in range(len(b[i])):
        a[i].append(0)

pprint.pprint(a)